"use client";

import { useEffect, useId, useRef, useState } from "react";
import { preparePhoto, type PreparedPhoto } from "./media";
import "./frames.css";

type Props = {
  file: File;
  remaining: number;
  onPick: (photo: PreparedPhoto, videoSec: number) => void;
  onClose: () => void;
};

type Pick = { sec: number; frame?: number };
const unavailable = "浏览器无法打开此视频。请用系统相册播放并截图，再按照片投稿。";
const failed = "无法截取这一帧。请换个时间点，或用系统相册截图后按照片投稿。";
const step = 0.04;

function time(sec: number) {
  const ticks = Math.round(Math.max(0, sec) * 100);
  const digits = (n: number) => String(n).padStart(2, "0");
  return Math.floor(ticks / 6000) + ":" + digits(Math.floor(ticks / 100) % 60) + "." + digits(ticks % 100);
}

/** Do not hand a text playlist or arbitrary URL to the media element. */
async function videoBlob(file: File) {
  const a = new Uint8Array(await file.slice(0, 32).arrayBuffer());
  if (a.length < 16) throw new Error(unavailable);
  const tag = String.fromCharCode(...a.subarray(4, 8));
  if (["ftyp", "moov", "mdat", "wide", "free"].includes(tag)) {
    const mov = file.type === "video/quicktime" || String.fromCharCode(...a.subarray(8, 12)) === "qt  ";
    return file.slice(0, file.size, mov ? "video/quicktime" : "video/mp4");
  }
  if (new DataView(a.buffer).getUint32(0) === 0x1a45dfa3) return file.slice(0, file.size, "video/webm");
  throw new Error(unavailable);
}

async function still(v: HTMLVideoElement): Promise<Blob> {
  const w = v.videoWidth, h = v.videoHeight;
  if (!w || !h || v.readyState < 2 || v.seeking) throw new Error(failed);
  const canvas = document.createElement("canvas");
  try {
    const ratio = Math.min(1, 4096 / Math.max(w, h));
    canvas.width = Math.max(1, Math.round(w * ratio));
    canvas.height = Math.max(1, Math.round(h * ratio));
    const ctx = canvas.getContext("2d", {alpha: false});
    if (!ctx) throw new Error(failed);
    ctx.imageSmoothingQuality = "high";
    ctx.drawImage(v, 0, 0, canvas.width, canvas.height);
    return await new Promise<Blob>((resolve, reject) => {
      canvas.toBlob(b => b ? resolve(b) : reject(new Error(failed)), "image/jpeg", 0.97);
    });
  } finally {
    canvas.width = canvas.height = 0;
  }
}

export default function VideoFrames({file, remaining, onPick, onClose}: Props) {
  const id = useId();
  const dialog = useRef<HTMLDialogElement>(null);
  const video = useRef<HTMLVideoElement>(null);
  const frameTime = useRef<number | undefined>(undefined);
  const generation = useRef(0);
  const working = useRef(false);
  const [duration, setDuration] = useState(0);
  const [seconds, setSeconds] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [ready, setReady] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [picked, setPicked] = useState<Pick[]>([]);
  const left = Math.max(0, Math.min(remaining, 9 - picked.length));

  useEffect(() => {
    const node = dialog.current!;
    const oldFocus = document.activeElement;
    const previous = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    if (typeof node.showModal === "function") node.showModal();
    else node.setAttribute("open", "");
    return () => {
      if (node.open) node.close?.();
      document.body.style.overflow = previous;
      if (oldFocus instanceof HTMLElement && oldFocus.isConnected) oldFocus.focus({preventScroll: true});
    };
  }, []);

  useEffect(() => {
    const v = video.current!;
    let active = true, src = "", handle: number | undefined;
    setDuration(0); setSeconds(0); setReady(false); setPlaying(false);
    setBusy(false); setError(""); setMessage(""); setPicked([]);
    working.current = false;
    frameTime.current = undefined;
    v.setAttribute("webkit-playsinline", "");
    v.setAttribute("x5-playsinline", "");
    function frame(_now: number, info: VideoFrameCallbackMetadata) {
      if (!active) return;
      if (!v.seeking) frameTime.current = info.mediaTime;
      handle = v.requestVideoFrameCallback(frame);
    }
    function failedOpen() { if (active) setError(unavailable); }
    v.addEventListener("error", failedOpen);
    void videoBlob(file).then(blob => {
      if (!active) return;
      src = URL.createObjectURL(blob);
      v.src = src;
      if (typeof v.requestVideoFrameCallback === "function") handle = v.requestVideoFrameCallback(frame);
    }).catch(failedOpen);
    return () => {
      active = false;
      generation.current++;
      if (handle !== undefined) v.cancelVideoFrameCallback?.(handle);
      v.removeEventListener("error", failedOpen);
      v.pause();
      v.removeAttribute("src");
      v.load();
      if (src) URL.revokeObjectURL(src);
    };
  }, [file]);

  function close() {
    generation.current++;
    video.current?.pause();
    onClose();
  }
  function sync() {
    const v = video.current;
    if (!v || !v.hasAttribute("src")) return;
    const end = Number.isFinite(v.duration) ? v.duration :
      v.seekable.length ? v.seekable.end(v.seekable.length - 1) : 0;
    setDuration(Number.isFinite(end) && end > 0 ? end : 0);
    setSeconds(v.currentTime);
    setReady(!v.seeking && v.readyState >= 2 && v.videoWidth > 0 && v.videoHeight > 0);
    setPlaying(!v.paused);
  }
  function seek(value: number) {
    const v = video.current;
    if (!v || !duration || busy) return;
    v.pause();
    frameTime.current = undefined;
    setMessage("");
    try {
      v.currentTime = Math.max(0, Math.min(value, duration));
      sync();
    } catch { setMessage(failed); }
  }
  function hasTime(sec: number) {
    return picked.some(p => Math.abs(p.sec - sec) < 0.005);
  }
  async function pick() {
    const v = video.current;
    if (!v || !left || working.current || !ready || error) return;
    v.pause();
    sync();
    if (v.seeking || v.readyState < 2) { setMessage("请稍等画面停稳后再试。"); return; }
    const sec = Math.round(v.currentTime * 1000) / 1000;
    const t = frameTime.current;
    const frame = t !== undefined && Math.abs(t - sec) < 0.12 ? t : undefined;
    if (hasTime(sec) || (frame !== undefined && picked.some(p => p.frame === frame))) {
      setMessage("这一帧已选，请换个时间点。");
      return;
    }
    const token = ++generation.current;
    working.current = true;
    setBusy(true); setMessage("");
    try {
      const blob = await still(v);
      if (generation.current !== token) return;
      const photo = await preparePhoto(new File([blob], "frame.jpg", {type: "image/jpeg"}));
      if (generation.current !== token) return;
      onPick(photo, sec);
      setPicked(p => [...p, {sec, frame}]);
    } catch {
      if (generation.current === token) setMessage(failed);
    } finally {
      if (generation.current === token) { working.current = false; setBusy(false); }
    }
  }

  const duplicate = !playing && hasTime(seconds);
  const status = error || (busy ? "正在本机提取照片…" : message ||
    (!left ? "已选满，点“完成”回到投稿页。" :
     duplicate ? "这一帧已选，请换个时间点。" :
     !ready ? "若暂无画面，请点播放后暂停。" :
     picked.length ? "照片已加入本次投稿，还可继续选帧。" : "播放或拖动选帧，微调时自动暂停。"));

  return (
    <dialog ref={dialog} className="mz-video-dialog" aria-modal="true"
      aria-labelledby={id + "-title"} aria-describedby={id + "-note"}
      onCancel={e => {e.preventDefault(); close();}}
      onKeyDown={e => {if (e.key === "Escape") {e.preventDefault(); e.stopPropagation(); close();}}}>
      <div className="mz-video-shell">
        <div className="mz-video-title">
          <h2 id={id + "-title"}>从视频选照片</h2>
          <span role="status">已选 {picked.length} 张</span>
        </div>
        <p id={id + "-note"} className="mz-video-note">只加入选中的画面，视频和声音留在本机。</p>
        <div className="mz-video-stage">
          <video ref={video} aria-label="本地视频" controls playsInline muted preload="metadata"
            disablePictureInPicture disableRemotePlayback controlsList="nodownload noremoteplayback"
            onLoadedMetadata={sync} onLoadedData={sync} onCanPlay={sync}
            onDurationChange={sync} onTimeUpdate={sync} onSeeked={sync} onEnded={sync}
            onPlay={() => { setMessage(""); sync(); }} onPause={sync}
            onSeeking={() => {frameTime.current = undefined; setMessage(""); sync();}} />
        </div>
        <div className="mz-video-control">
          <div className="mz-video-track">
            <span>{time(seconds)}</span>
            <input type="range" aria-label="视频位置" aria-valuetext={time(seconds)}
              min={0} max={duration || 1} step={0.001} value={Math.min(duration, seconds)}
              disabled={!duration || !!error || busy} onChange={e => seek(e.currentTarget.valueAsNumber)} />
            <span>{duration ? time(duration) : "—"}</span>
          </div>
          <div className="mz-video-row">
            <button type="button" aria-label="向前 0.04 秒" disabled={!duration || !!error || busy || seconds <= 0}
              onClick={() => seek(seconds - step)}>−0.04 秒</button>
            <button type="button" aria-label="向后 0.04 秒" disabled={!duration || !!error || busy || seconds >= duration}
              onClick={() => seek(seconds + step)}>+0.04 秒</button>
            <span>还可选 {left} 张</span>
          </div>
        </div>
        <p className={"mz-video-status" + (error || message === failed ? " mz-video-error" : "")}
          role="status">{status}</p>
        <div className="mz-video-footer">
          <button type="button" onClick={close}>{picked.length ? "完成" : "关闭"}</button>
          <button type="button" className="mz-video-pick" onClick={pick}
            disabled={!!error || !ready || busy || !left || duplicate}>
            {busy ? "提取中…" : duplicate ? "已选这一帧" : "选取当前帧"}
          </button>
        </div>
      </div>
    </dialog>
  );
}
