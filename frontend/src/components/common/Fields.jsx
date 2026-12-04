import { useId } from 'react';

export function Input({ label, className = '', ...props }) {
  const id = useId();
  return <div className={`field ${className}`}><label htmlFor={id}>{label}</label><input id={id} {...props} /></div>;
}

export function Select({ label, children, className = '', ...props }) {
  const id = useId();
  return <div className={`field ${className}`}><label htmlFor={id}>{label}</label><select id={id} {...props}>{children}</select></div>;
}

export function Textarea({ label, ...props }) {
  const id = useId();
  return <div className="field"><label htmlFor={id}>{label}</label><textarea id={id} rows="3" {...props} /></div>;
}
