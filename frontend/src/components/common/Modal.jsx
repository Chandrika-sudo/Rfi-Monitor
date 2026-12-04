import { useEffect, useRef } from 'react';
import { createPortal } from 'react-dom';
import { X } from 'lucide-react';

export default function Modal({ title, on_close, busy = false, children }) {
  const dialog = useRef(null);
  useEffect(() => {
    const previous = document.activeElement;
    const element = dialog.current;
    if (!element.open) element.showModal();
    return () => {
      element.close();
      previous?.focus();
    };
  }, []);
  function cancel(event) {
    event.preventDefault();
    if (!busy) on_close();
  }
  return createPortal(<dialog ref={dialog} className="modal" aria-label={title}
    onCancel={cancel}>
    <header><h2>{title}</h2><button type="button" aria-label="Close dialog" disabled={busy} onClick={on_close}><X size={20} /></button></header>
    {children}
  </dialog>, document.body);
}
