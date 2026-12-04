export default function Button({ variant = 'primary', className = '', children, type = 'button', ...props }) {
  return <button type={type} className={`button button-${variant} ${className}`} {...props}>{children}</button>;
}
