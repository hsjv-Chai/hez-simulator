"use client";

import {
  useEffect, useId, useRef, useState, type CSSProperties,
  type KeyboardEvent, type PointerEvent,
} from "react";
import { maskPhoto, type CoverRect, type PreparedPhoto } from "./media";
import "./mask.css";

type EditorProps = {
  photo: PreparedPhoto;
  onApply: (next: PreparedPhoto) => void;
  onCancel: () => void;
};

type Point = { x: number; y: number };
type Drag = { id: number; at: Point; panStart?: Point };
const origin = {x: 0, y: 0};
const center = {x: 0.5, y: 0.5};

function clamp(n: number, lower = 0, upper = 1) {
  return Math.min(upper, Math.max(lower, n));
}
function rectangle(a: Point, b: Point): CoverRect {
  return { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y),
    w: Math.abs(a.x - b.x), h: Math.abs(a.y - b.y) };
}
function cssRect(r: CoverRect): CSSProperties {
  return { left: r.x * 100 + "%", top: r.y * 100 + "%",
    width: r.w * 100 + "%", height: r.h * 100 + "%" };
}

export default function MaskEditor({ photo, onApply, onCancel }: EditorProps) {
  const id = useId();
  const modal = useRef<HTMLDialogElement>(null);
  const stage = useRef<HTMLDivElement>(null);
  const board = useRef<HTMLDivElement>(null);
  const drag = useRef<Drag | null>(null);
  const job = useRef(0);
  const [url, setUrl] = useState("");
  const [ready, setReady] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [size, setSize] = useState({w: 0, h: 0});
  const [zoom, setZoom] = useState(1);
  const [move, setMove] = useState(false);
  const [pan, setPan] = useState(origin);
  const [covers, setCovers] = useState<CoverRect[]>([]);
  const [draft, setDraft] = useState<CoverRect | null>(null);
  const [cursor, setCursor] = useState<Point | null>(null);
  const [corner, setCorner] = useState<Point | null>(null);

  useEffect(() => {
    const dialog = modal.current!, frame = stage.current!;
    const oldFocus = document.activeElement;
    const previous = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    if (typeof dialog.showModal === "function") dialog.showModal();
    else dialog.setAttribute("open", "");
    board.current?.focus({preventScroll: true});
    function measure() {
      setSize({w: frame.clientWidth, h: frame.clientHeight});
    }
    const observer = typeof ResizeObserver === "undefined" ? null : new ResizeObserver(measure);
    observer?.observe(frame);
    window.addEventListener("resize", measure);
    measure();
    return () => {
      observer?.disconnect();
      window.removeEventListener("resize", measure);
      if (dialog.open) dialog.close?.();
      document.body.style.overflow = previous;
      if (oldFocus instanceof HTMLElement && oldFocus.isConnected) oldFocus.focus({preventScroll: true});
    };
  }, []);

  useEffect(() => {
    const src = URL.createObjectURL(photo.blob);
    setUrl(src);
    setReady(false); setBusy(false); setError("");
    setCovers([]); setDraft(null); setCorner(null); setCursor(null);
    setZoom(1); setPan(origin); setMove(false);
    drag.current = null;
    return () => { job.current++; URL.revokeObjectURL(src); };
  }, [photo.blob]);

  const scale = Math.min(size.w / photo.width, size.h / photo.height) * zoom;
  const w = scale * photo.width, h = scale * photo.height;
  function bounded(p: Point, width = w, height = h): Point {
    const x = Math.max(0, (width - size.w) / 2);
    const y = Math.max(0, (height - size.h) / 2);
    return {x: clamp(p.x, -x, x), y: clamp(p.y, -y, y)};
  }
  const offset = bounded(pan);
  function clearDraft() {
    drag.current = null;
    setDraft(null); setCorner(null); setCursor(null);
  }
  function resize(next: number) {
    clearDraft();
    const factor = next / zoom;
    setPan(bounded({x: offset.x * factor, y: offset.y * factor}, w * factor, h * factor));
    setZoom(next);
    if (next === 1) setMove(false);
  }
  function undo() {
    if (busy) return;
    if (draft || corner || drag.current) clearDraft();
    else setCovers(old => old.slice(0, -1));
    setError("");
  }
  function commit(r: CoverRect) {
    setDraft(null); setCorner(null);
    if (r.w * w < 2 || r.h * h < 2) {
      setError("范围太小，请拖出一个方框。");
      return;
    }
    setError("");
    setCovers(old => [...old, r]);
  }
  function point(e: PointerEvent<HTMLDivElement>) {
    const box = e.currentTarget.getBoundingClientRect();
    return {x: clamp((e.clientX - box.left) / box.width), y: clamp((e.clientY - box.top) / box.height)};
  }
  function down(e: PointerEvent<HTMLDivElement>) {
    if (busy || !ready || drag.current || !e.isPrimary || e.button !== 0) return;
    e.preventDefault();
    e.currentTarget.focus({preventScroll: true});
    e.currentTarget.setPointerCapture(e.pointerId);
    setCursor(null); setCorner(null); setDraft(null); setError("");
    drag.current = move ?
      {id: e.pointerId, at: {x: e.clientX, y: e.clientY}, panStart: offset} :
      {id: e.pointerId, at: point(e)};
  }
  function track(e: PointerEvent<HTMLDivElement>, done: boolean) {
    const d = drag.current;
    if (!d || d.id !== e.pointerId) return;
    if (done) drag.current = null;
    if (d.panStart) {
      setPan(bounded({x: d.panStart.x + e.clientX - d.at.x, y: d.panStart.y + e.clientY - d.at.y}));
    } else {
      const r = rectangle(d.at, point(e));
      if (done) commit(r); else setDraft(r);
    }
  }
  function lost(e: PointerEvent<HTMLDivElement>) {
    if (drag.current?.id === e.pointerId) clearDraft();
  }

  function keys(e: KeyboardEvent<HTMLDivElement>) {
    if (busy || !ready || drag.current) return;
    const p = cursor ?? {x: 0.5 - offset.x / w, y: 0.5 - offset.y / h};
    if ([" ", "Enter"].includes(e.key)) {
      e.preventDefault();
      if (e.repeat) return;
      setMove(false); setCursor(p); setError("");
      if (corner) commit(rectangle(corner, p));
      else setCorner(p);
      return;
    }
    if (["Backspace", "Delete"].includes(e.key)) { e.preventDefault(); undo(); return; }
    if (!e.key.startsWith("Arrow")) return;
    e.preventDefault();
    const step = (e.shiftKey ? 0.08 : 0.0125) / zoom;
    const next = {
      x: clamp(p.x + (e.key === "ArrowLeft" ? -step : e.key === "ArrowRight" ? step : 0)),
      y: clamp(p.y + (e.key === "ArrowUp" ? -step : e.key === "ArrowDown" ? step : 0)),
    };
    setMove(false); setCursor(next);
    if (corner) setDraft(rectangle(corner, next));
    const dx = (next.x - center.x) * w + offset.x;
    const dy = (next.y - center.y) * h + offset.y;
    if (Math.abs(dx) > size.w / 2 - 12 || Math.abs(dy) > size.h / 2 - 12)
      setPan(bounded({x: (0.5 - next.x) * w, y: (0.5 - next.y) * h}));
  }
  function cancel() {
    job.current++;
    onCancel();
  }
  function dialogKeys(e: KeyboardEvent<HTMLDialogElement>) {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); cancel(); return; }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") {
      e.preventDefault(); undo(); return;
    }
    if (e.key !== "Tab") return;
    const active = Array.from(e.currentTarget.querySelectorAll<HTMLElement>('button:not([disabled]),[tabindex="0"]'));
    const at = active.indexOf(document.activeElement as HTMLElement);
    if (at < 0 || (e.shiftKey ? at === 0 : at === active.length - 1)) {
      e.preventDefault();
      active[e.shiftKey ? active.length - 1 : 0]?.focus();
    }
  }
  async function apply() {
    if (!covers.length || busy || draft || corner || drag.current || !ready) return;
    const token = ++job.current;
    setBusy(true); setError("");
    try {
      const next = await maskPhoto(photo, covers);
      if (job.current === token) onApply(next);
    } catch {
      if (job.current === token) setError("未能保存遮挡，请稍后重试。");
    } finally {
      if (job.current === token) setBusy(false);
    }
  }

  return (
    <dialog className="mz-dialog" ref={modal} aria-modal="true" aria-labelledby={id + "-title"}
      aria-describedby={id + "-note"} onKeyDown={dialogKeys}
      onCancel={e => { e.preventDefault(); cancel(); }}>
      <div className="mz-shell">
        <div className="mz-heading">
          <h2 id={id + "-title"}>遮挡个人信息</h2>
          <span>仅在本机处理</span>
        </div>
        <p className="mz-note" id={id + "-note"}>
          拖动盖住人脸、姓名或车牌，边缘多留一点。可以画多个框。
        </p>
        <div className="mz-tools">
          <button type="button" aria-label="缩小照片" disabled={busy || zoom === 1} onClick={() => resize(zoom / 2)}>−</button>
          <span className="mz-ratio" aria-live="polite">{zoom}×</span>
          <button type="button" aria-label="放大照片" disabled={busy || zoom >= 4} onClick={() => resize(zoom * 2)}>＋</button>
          <button type="button" aria-pressed={move} aria-label="移动照片" disabled={busy || zoom === 1}
            onClick={() => { clearDraft(); setMove(!move); }}>移动</button>
          <span className="mz-count" role="status">{covers.length} 处</span>
        </div>
        <div ref={stage} className="mz-stage">
          <div className={"mz-board" + (move ? " mz-panning" : "")} ref={board}
            style={{width: w, height: h, left: (size.w - w) / 2 + offset.x, top: (size.h - h) / 2 + offset.y}}
            tabIndex={0} role="group" aria-label="照片遮挡区" aria-describedby={id + "-keys"}
            onPointerDown={down} onPointerMove={e => track(e, false)}
            onPointerUp={e => track(e, true)} onPointerCancel={lost} onLostPointerCapture={lost}
            onKeyDown={keys} onContextMenu={e => e.preventDefault()}>
            {url && <img src={url} alt="待遮挡的照片" draggable={false} onLoad={() => setReady(true)}
              onError={() => {setError("无法打开这张照片，请取消后重新选择。"); setReady(false);}} />}
            {covers.map((r, i) => <span key={i} aria-hidden="true" className="mz-rect" style={cssRect(r)} />)}
            {draft && <span aria-hidden="true" className="mz-rect mz-draft" style={cssRect(draft)} />}
            {cursor && <span aria-hidden="true" className="mz-cross"
              style={{left: cursor.x * 100 + "%", top: cursor.y * 100 + "%"}} />}
          </div>
        </div>
        <p id={id + "-keys"} className="mz-sr">方向键移动，回车设定起点和终点。退格撤回，Esc 取消。</p>
        <span className="mz-sr" aria-live="polite">{cursor &&
          ("从左 " + Math.round(cursor.x * 100) + "%，从上 " + Math.round(cursor.y * 100) + "%。" +
           (corner ? "回车定终点" : "回车定起点"))}</span>
        <p className={"mz-status" + (error ? " mz-error" : "")} role="status">
          {error || (busy ? "正在保存…" : move ? "拖动查看细节，再点“移动”恢复画框。" :
            cursor ? "方向键移动，回车选角，退格撤回。" : "确认前可撤回。原片不会被修改。")}
        </p>
        <div className="mz-footer">
          <button type="button" onClick={cancel}>取消</button>
          <button type="button" onClick={undo} disabled={busy || (!covers.length && !draft && !corner)}>撤回</button>
          <button type="button" className="mz-apply" onClick={apply}
            disabled={!ready || busy || !covers.length || !!draft || !!corner}>{busy ? "处理中…" : "确认遮挡"}</button>
        </div>
      </div>
    </dialog>
  );
}
