import { Appearance } from "@/components/Common/Appearance"
import { Logo } from "@/components/Common/Logo"
import { Footer } from "./Footer"

interface AuthLayoutProps {
  title: string
  children: React.ReactNode
}

export function AuthLayout({ title, children }: AuthLayoutProps) {
  return (
    <div className="grid min-h-svh lg:grid-cols-2">
      <div className="hidden items-center justify-center border-r bg-muted/50 lg:flex">
        <Logo variant="full" className="h-16" asLink={false} />
      </div>
      <div className="flex flex-col gap-4 p-6 md:p-10">
        <header className="flex items-center justify-between lg:justify-end">
          <Logo variant="full" className="h-7 lg:hidden" asLink={false} />
          <Appearance />
        </header>
        <main
          className="flex flex-1 items-center justify-center"
          aria-labelledby="auth-title"
        >
          <div className="grid w-full max-w-xs gap-6">
            <h1
              id="auth-title"
              className="text-center text-2xl font-semibold tracking-tight"
            >
              {title}
            </h1>
            {children}
          </div>
        </main>
        <Footer />
      </div>
    </div>
  )
}
