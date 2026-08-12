import { NavLink, Outlet } from "react-router-dom";
import { Logo } from "./Logo";

const nav = [
  { to: "/", label: "Check" },
  { to: "/how-it-works", label: "How it works" },
  { to: "/learn", label: "Learn" },
  { to: "/history", label: "History" },
];

export function Layout() {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="sticky top-0 z-40 border-b border-ink-900/5 bg-paper-50/80 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3.5 sm:px-6">
          <NavLink to="/" className="focus-ring rounded-lg">
            <Logo />
          </NavLink>
          <nav className="hidden items-center gap-1 md:flex">
            {nav.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `rounded-full px-3.5 py-1.5 text-sm transition ${
                    isActive
                      ? "bg-ink-900 text-paper-50"
                      : "text-ink-700 hover:bg-paper-200/70"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
          <NavLink
            to="/#check"
            className="focus-ring rounded-full bg-teal-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-teal-700"
          >
            Check information
          </NavLink>
        </div>
        <nav className="flex gap-1 overflow-x-auto border-t border-ink-900/5 px-3 py-2 md:hidden">
          {nav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.to === "/"}
              className={({ isActive }) =>
                `whitespace-nowrap rounded-full px-3 py-1 text-sm ${
                  isActive ? "bg-ink-900 text-paper-50" : "text-ink-700"
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      <footer className="border-t border-ink-900/8 bg-ink-950 text-paper-200">
        <div className="mx-auto grid max-w-6xl gap-8 px-4 py-12 sm:px-6 md:grid-cols-3">
          <div>
            <Logo className="[&_span]:text-paper-50" />
            <p className="mt-3 max-w-xs text-sm leading-relaxed text-paper-200/70">
              Built to slow the share reflex. TruthLens explains claims, it does not
              crown itself as the last word.
            </p>
          </div>
          <div className="text-sm">
            <p className="mb-2 font-medium text-paper-50">Product</p>
            <ul className="space-y-1.5 text-paper-200/70">
              <li>
                <NavLink to="/how-it-works" className="hover:text-paper-50">
                  How it works
                </NavLink>
              </li>
              <li>
                <NavLink to="/learn" className="hover:text-paper-50">
                  Learn to spot misinformation
                </NavLink>
              </li>
              <li>
                <NavLink to="/history" className="hover:text-paper-50">
                  Your checks
                </NavLink>
              </li>
            </ul>
          </div>
          <div className="text-sm text-paper-200/70">
            <p className="mb-2 font-medium text-paper-50">A note on truth</p>
            <p className="leading-relaxed">
              AI analysis can be wrong. Always verify important information using
              primary and authoritative sources. We distinguish fact, opinion,
              prediction, satire, and unverified claims — and we never invent evidence.
            </p>
          </div>
        </div>
        <div className="border-t border-white/5 py-4 text-center text-xs text-paper-200/40">
          © {new Date().getFullYear()} TruthLens · Built for careful sharing
        </div>
      </footer>
    </div>
  );
}
