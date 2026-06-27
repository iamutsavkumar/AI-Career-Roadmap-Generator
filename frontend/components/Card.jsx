export default function Card({ children, className = '', padded = true }) {
  return (
    <div
      className={`bg-white border border-hairline rounded-md shadow-card ${
        padded ? 'p-5 md:p-6' : ''
      } ${className}`}
    >
      {children}
    </div>
  )
}
