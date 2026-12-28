import '@easy-viet/ui/theme.css'
import '@easy-viet/ui/layout.css'
import './web.css'
export const metadata = {
  title: 'Easy Viet',
  description: 'Learn Vietnamese through everyday conversations.',
}
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
