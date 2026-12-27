/** Browser-only preparation. These checks improve local feedback. Validate uploads on the server too. */
export type PreparedPhoto = {
  blob: Blob;
  width: number;
  height: number;
  shotDate?: string;
};

export type CoverRect = { x: number; y: number; w: number; h: number };

const MiB = 1024 * 1024;
const longest = 4096;
const badFile = "照片内容不完整或格式不符，请重新导出为 JPG 再试。";
const stillOnly = "只能提交静态照片，请先选取一帧并导出为 JPG。";
const decodeError = "浏览器无法读取这张照片，请将它导出为 JPG 后重试。";

function check(value: unknown, message = badFile): asserts value {
  if (!value) throw new Error(message);
}

function checkSize(w: number, h: number, maxPixels = 64 * MiB) {
  check(w > 0 && h > 0);
  check(Math.max(w, h) <= 32768 && w * h <= maxPixels,
    "原图像素过高，请先缩小尺寸，再提交照片。");
}

function ascii(a: Uint8Array, p: number, n: number) {
  return String.fromCharCode(...a.subarray(p, p + n));
}

/** Only follow IFD0 -> ExifIFD -> DateTimeOriginal. Never read GPS, device or identity tags. */
function captureDate(segment: Uint8Array): string | undefined {
  const bytes = ascii(segment, 0, 6) === "Exif\0\0" ? segment.subarray(6) : segment;
  if (bytes.length < 8) return;
  const order = ascii(bytes, 0, 2);
  if (order !== "II" && order !== "MM") return;
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  const short = (at: number) => view.getUint16(at, order === "II");
  const long = (at: number) => view.getUint32(at, order === "II");
  if (short(2) !== 42) return;

  function tag(start: number, id: number, type: number, size: number) {
    if (start < 8 || start + 2 > bytes.length) return;
    const count = short(start);
    if (count > 1024 || start + 2 + count * 12 > bytes.length) return;
    for (let i = 0; i < count; i++) {
      const k = start + 2 + i * 12;
      if (short(k) === id && short(k + 2) === type && long(k + 4) === size) return long(k + 8);
    }
  }
  const ifd = tag(long(4), 0x8769, 4, 1);
  const offset = ifd && tag(ifd, 0x9003, 2, 20);
  if (!offset || offset + 20 > bytes.length) return;
  const text = ascii(bytes, offset, 19);
  const match = /^(\d{4}):(\d{2}):(\d{2}) \d{2}:\d{2}:\d{2}$/.exec(text);
  if (!match) return;
  const day = match.slice(1).join("-");
  const d = new Date(day + "T00:00:00Z");
  if (Number.isFinite(d.getTime()) && d.toISOString().slice(0, 10) === day &&
      +match[1] >= 1900 && new Date(day + "T00:00:00") <= new Date()) return day;
}

/** Walk a bounded number of length-delimited chunks before allocating pixel memory. */
function identify(a: Uint8Array) {
  const view = new DataView(a.buffer, a.byteOffset, a.byteLength);
  const text = (p: number, n = 4) => ascii(a, p, n);
  const u32 = (p: number, le = false) => view.getUint32(p, le);
  const u16 = (p: number, le = false) => view.getUint16(p, le);
  let width = 0, height = 0, shotDate: string | undefined;
  let mime = "";
  check(a.length >= 16);
  if (u16(0) === 0xffd8) {
    mime = "image/jpeg";
    let scan = 0;
    for (let k = 0, p = 2; k < 4096 && p + 4 <= a.length; k++) {
      check(a[p++] === 0xff);
      while (a[p] === 0xff) p++;
      check(p + 3 <= a.length);
      const marker = a[p++], size = u16(p);
      const end = p + size;
      check(size >= 2 && end <= a.length);
      if (marker === 0xe1 && !shotDate && text(p + 2, 6) === "Exif\0\0") {
        shotDate = captureDate(a.subarray(p + 2, end));
      }
      if ([0xc0, 0xc1, 0xc2].includes(marker)) {
        check(!width && size >= 11);
        height = u16(p + 3);
        width = u16(p + 5);
      }
      if (marker === 0xda) { scan = end; break; }
      p = end;
    }
    // Some phones append motion data after EOI. It never goes into the output.
    const eoi = a.lastIndexOf(0xd9);
    check(scan > 0 && eoi > scan);
    if (a[eoi - 1] !== 0xff) {
      let i = a.indexOf(0xff, scan);
      while (i >= 0 && a[i + 1] !== 0xd9) i = a.indexOf(0xff, i + 1);
      check(i > scan);
    }
  } else if (u32(0) === 0x89504e47 && u32(4) === 0x0d0a1a0a) {
    mime = "image/png";
    check(a.length >= 45 && text(12) === "IHDR" && u32(8) === 13);
    width = u32(16);
    height = u32(20);
    checkSize(width, height, 32 * MiB);
    let data = false, end = false;
    for (let p = 33, k = 0; p + 12 <= a.length && k < 16384; k++) {
      const type = text(p + 4), n = u32(p);
      check(n <= a.length - p - 12 && type !== "IHDR");
      check(!["acTL", "fcTL", "fdAT"].includes(type), stillOnly);
      if (type === "eXIf") shotDate = captureDate(a.subarray(p + 8, p + 8 + n));
      if (type === "IDAT") data = true;
      if (type === "IEND") { end = n === 0; break; }
      p += n + 12;
    }
    check(data && end);
  } else if (text(0) === "RIFF" && text(8) === "WEBP") {
    mime = "image/webp";
    check(u32(4, true) === a.length - 8);
    let extendedW = 0, extendedH = 0;
    for (let p = 12, k = 0; p + 8 <= a.length && k < 4096; k++) {
      const type = text(p), n = u32(p + 4, true), start = p + 8;
      check(n <= a.length - start);
      check(type !== "ANIM" && type !== "ANMF", stillOnly);
      if (type === "VP8X") {
        check(n === 10);
        check(!(a[start] & 2), stillOnly);
        extendedW = (u32(start + 4, true) & 0xffffff) + 1;
        extendedH = (u32(start + 6, true) >>> 8) + 1;
        checkSize(extendedW, extendedH, 32 * MiB);
      } else if (type === "VP8 ") {
        check(!width && n >= 10 && (u32(start + 2) & 0xffffff) === 0x9d012a);
        width = u16(start + 6, true) & 0x3fff;
        height = u16(start + 8, true) & 0x3fff;
      } else if (type === "VP8L") {
        check(!width && n >= 5 && a[start] === 0x2f);
        const wh = u32(start + 1, true);
        width = (wh & 0x3fff) + 1;
        height = ((wh >>> 14) & 0x3fff) + 1;
      } else if (type === "EXIF") {
        shotDate = captureDate(a.subarray(start, start + n));
      }
      p = start + n + (n & 1);
    }
    if (extendedW) check(extendedW === width && extendedH === height);
    checkSize(width, height, 32 * MiB);
  } else if (text(4) === "ftyp") {
    // Still HEIC where the browser has a decoder. Skip auxiliary image data.
    mime = "image/heic";
    const ftyp = u32(0);
    check(ftyp >= 16 && ftyp <= Math.min(a.length, 4096));
    let heic = false;
    for (let p = 8; p + 4 <= ftyp; p += 4) {
      if (p === 12) continue;
      const brand = text(p);
      check(!["msf1","hevc","hevx","hevm","hevs","avis"].includes(brand), stillOnly);
      if (brand === "heic" || brand === "heix") heic = true;
    }
    check(heic, "请使用 JPG、PNG、WebP 或此浏览器可读取的 HEIC 照片。");
    const nested = ["meta", "iprp", "ipco", "ispe"];
    let remaining = 8192;
    function boxes(start: number, limit: number, level: number) {
      for (let p = start; p + 8 <= limit;) {
        const n = u32(p) || (limit - p), type = text(p + 4);
        check(n >= 8 && n <= limit - p && --remaining > 0);
        check(type !== "moov", stillOnly);
        if (type === nested[level]) {
          if (type === "ispe") {
            check(n >= 20);
            const w = u32(p + 12), h = u32(p + 16);
            checkSize(w, h);
            if (w * h > width * height) { width = w; height = h; }
          } else boxes(p + (level === 0 ? 12 : 8), p + n, level + 1);
        }
        p += n;
      }
    }
    boxes(ftyp, a.length, 0);
  } else {
    throw new Error("请使用 JPG、PNG、WebP 或此浏览器可读取的 HEIC 静态照片。");
  }
  checkSize(width, height);
  return { width, height, mime, shotDate };
}

async function inspect(file: File) {
  check(file.size > 0, "这张照片是空的，请换一张。");
  check(file.size <= 25 * MiB, "单张照片不能超过 25 MB，请先压缩或缩小尺寸。");
  const info = identify(new Uint8Array(await file.arrayBuffer()));
  const aliases: Record<string, string> = {
    "image/jpg": "image/jpeg", "image/pjpeg": "image/jpeg",
    "image/x-png": "image/png", "image/heif": "image/heic",
  };
  const type = file.type.toLowerCase().split(";")[0];
  check(!type || type === "application/octet-stream" || (aliases[type] ?? type) === info.mime);
  check(!/\.(svgz?|gif|html?|xml|pdf|exe|js)$/i.test(file.name));
  return info;
}

/** Rebuild the image from pixels, independent of the input filename and metadata.
 *  Also strip application segments and comments added by the browser's encoder. */
async function cleanJpeg(blob: Blob) {
  const a = new Uint8Array(await blob.arrayBuffer());
  check(a[0] === 0xff && a[1] === 0xd8 && a[a.length - 2] === 0xff && a[a.length - 1] === 0xd9);
  const parts: BlobPart[] = [];
  let keep = 0;
  for (let p = 2; p + 4 <= a.length;) {
    const start = p;
    check(a[p] === 0xff);
    while (a[p] === 0xff) p++;
    const marker = a[p++];
    if (marker === 0xda) {
      parts.push(blob.slice(keep));
      return new Blob(parts, {type: "image/jpeg"});
    }
    const size = a[p] * 256 + a[p + 1];
    check(size >= 2 && size <= a.length - p);
    if (marker === 0xfe || (marker >= 0xe0 && marker <= 0xef)) {
      parts.push(blob.slice(keep, start));
      keep = p + size;
    }
    p += size;
  }
  throw new Error(decodeError);
}

async function exportImage(source: Blob, shotDate?: string, covers: readonly CoverRect[] = []): Promise<PreparedPhoto> {
  const image = new Image();
  const url = URL.createObjectURL(source);
  const canvas = document.createElement("canvas");
  const err = source.type === "image/heic" ?
    "此浏览器无法读取这张 HEIC，请先将它导出为 JPG。" : decodeError;
  try {
    // Modern mobile and desktop browsers orient <img> from the image itself.
    // Draw using the oriented dimensions, without applying a second transform.
    await new Promise<void>((resolve, reject) => {
      image.onload = () => resolve();
      image.onerror = () => reject(new Error(err));
      image.src = url;
    });
    const w = image.naturalWidth, h = image.naturalHeight;
    checkSize(w, h);
    const limit = Math.min(1, longest / Math.max(w, h));
    for (const reduction of [1, 0.8, 0.6]) {
      const width = Math.max(1, Math.round(w * limit * reduction));
      const height = Math.max(1, Math.round(h * limit * reduction));
      canvas.width = width;
      canvas.height = height;
      const ctx = canvas.getContext("2d", {alpha: false});
      if (!ctx) continue;
      ctx.fillStyle = "#ffffff";
      ctx.fillRect(0, 0, width, height);
      ctx.imageSmoothingQuality = "high";
      ctx.drawImage(image, 0, 0, width, height);
      ctx.fillStyle = "#111a2e";
      for (const r of covers) {
        const x = Math.floor(r.x * width), y = Math.floor(r.y * height);
        const right = Math.ceil((r.x + r.w) * width), bottom = Math.ceil((r.y + r.h) * height);
        check(right > x && bottom > y, "遮挡位置无效，请重新选择。");
        // Round outwards. Keep the replacement opaque even at the rectangle edge.
        ctx.fillRect(x, y, right - x, bottom - y);
      }
      for (const quality of [0.94, 0.88, 0.81]) {
        const blob = await new Promise<Blob | null>((resolve) => canvas.toBlob(resolve, "image/jpeg", quality));
        if (!blob) break;
        if (blob.type === "image/jpeg" && blob.size > 0 && blob.size <= 8 * MiB) {
          const result = await cleanJpeg(blob);
          return {blob: result, width, height, ...(shotDate ? {shotDate} : {})};
        }
      }
    }
    throw new Error("浏览器无法压缩这张照片，请缩小尺寸后再试。");
  } finally {
    canvas.width = canvas.height = 0;
    image.onload = image.onerror = null;
    image.removeAttribute("src");
    URL.revokeObjectURL(url);
  }
}

// Serialise pixel-heavy work even if a picker queues several files in parallel.
let tail: Promise<void> = Promise.resolve();
function serialise(work: () => Promise<PreparedPhoto>) {
  const next = tail.then(work);
  tail = next.then(() => undefined, () => undefined);
  return next;
}

export async function preparePhoto(file: File): Promise<PreparedPhoto> {
  return serialise(async () => {
    const info = await inspect(file);
    return exportImage(file.slice(0, file.size, info.mime), info.shotDate);
  });
}

export function maskPhoto(photo: PreparedPhoto, covers: readonly CoverRect[]): Promise<PreparedPhoto> {
  const copy = covers.map(r => ({...r}));
  return serialise(() => exportImage(photo.blob, photo.shotDate, copy));
}
