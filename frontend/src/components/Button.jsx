export default function Button({
  children,
  variant = 'primary',
  size = 'md',
  className = '',
  disabled = false,
  type = 'button',
  onClick,
  ...rest
}) {
  const base =
    'inline-flex items-center justify-center gap-2 font-medium transition-colors rounded disabled:opacity-50 disabled:cursor-not-allowed'

  const variants = {
    primary: 'bg-ink text-paper hover:bg-ink-soft',
    accent: 'bg-route text-white hover:bg-route-dark',
    secondary: 'bg-transparent border border-ink/20 text-ink hover:border-ink/40 hover:bg-paper-dim',
    ghost: 'bg-transparent text-ink-soft hover:text-ink hover:bg-paper-dim',
    danger: 'bg-transparent border border-red-300 text-red-600 hover:bg-red-50',
  }

  const sizes = {
    sm: 'text-sm px-3 py-1.5',
    md: 'text-sm px-4 py-2.5',
    lg: 'text-base px-6 py-3',
  }

  return (
    <button
      type={type}
      disabled={disabled}
      onClick={onClick}
      className={`${base} ${variants[variant]} ${sizes[size]} ${className}`}
      {...rest}
    >
      {children}
    </button>
  )
}
