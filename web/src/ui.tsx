import { useEffect, useRef, useState, type ReactNode } from "react";
import {
  X,
  Menu,
  BookOpen,
  Info,
  LayoutGrid,
  Users,
  ChartLine,
  Target,
  MessagesSquare,
  FlaskConical,
  ShieldCheck,
  ChevronDown,
  ArrowUpRight,
} from "lucide-react";
import {
  pages,
  routes,
  type Page,
  author,
  github,
  linkedin,
  type Rate,
  type Score,
} from "./data";
import logo from "./generated/meridian.png";

export type Panel =
  | "Methodology"
  | "About the project"
  | "Participation details"
  | "Response rate"
  | "Usable responses"
  | Rate
  | Score;
export type Open = (p: Panel) => void;
export function Links() {
  return (
    <span className="links inline-flex gap-4">
      {[
        [github, "GitHub"],
        [linkedin, "LinkedIn"],
      ].map(([url, label]) => (
        <a href={url} key={label} target="_blank" rel="noreferrer">
          {label}
          <ArrowUpRight size={14} />
        </a>
      ))}
    </span>
  );
}
const icons = {
  overview: LayoutGrid,
  experience: Users,
  trends: ChartLine,
  retention: Target,
  feedback: MessagesSquare,
  measurement: FlaskConical,
  governance: ShieldCheck,
};
export function Nav({ open, page }: { open: Open; page: Page }) {
  const [expanded, set] = useState(false);
  const ref = useRef<HTMLElement>(null);
  const Current = icons[page];
  useEffect(() => {
    function outside(e: Event) {
      if (!ref.current?.contains(e.target as Node)) set(false);
    }
    function escape(e: KeyboardEvent) {
      if (e.key === "Escape" && expanded) {
        ref.current
          ?.querySelector<HTMLButtonElement>(
            window.matchMedia("(max-width:767px)").matches
              ? ".mobileMenu"
              : ".pagePicker",
          )
          ?.focus();
        set(false);
      }
    }
    document.addEventListener("pointerdown", outside);
    document.addEventListener("focusin", outside);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("focusin", outside);
      document.removeEventListener("keydown", escape);
    };
  }, [expanded]);
  function show(p: Panel) {
    set(false);
    open(p);
  }
  return (
    <header ref={ref}>
      <div className="wrap flex items-center h-full">
        <a
          className="brand"
          href="#overview"
          aria-label="Meridian Workforce Solutions home"
          onClick={() => set(false)}
        >
          <img src={logo} alt="Meridian Workforce Solutions" />
        </a>
        <span className="product">Employee Listening</span>
        <button
          className="mobileMenu icon"
          aria-label="Toggle menu"
          aria-expanded={expanded}
          onClick={() => set(!expanded)}
        >
          {expanded ? <X /> : <Menu />}
        </button>
        <nav className={expanded ? "expanded" : ""} aria-label="Application">
          <button
            className="pagePicker"
            aria-expanded={expanded}
            title="Choose page"
            onClick={() => set(!expanded)}
          >
            <Current />
            {page === "overview" ? "Overview" : pages[page]}
            <ChevronDown />
          </button>
          {expanded && (
            <div className="destinations">
              {routes.map((key) => {
                const Icon = icons[key];
                return (
                  <a
                    href={"#" + key}
                    key={key}
                    aria-current={key === page ? "page" : undefined}
                    onClick={() => set(false)}
                  >
                    <Icon />
                    {pages[key]}
                  </a>
                );
              })}
            </div>
          )}
          <button onClick={() => show("Methodology")}>
            <BookOpen />
            Methodology
          </button>
          <button onClick={() => show("About the project")}>
            <Info />
            About
          </button>
        </nav>
      </div>
    </header>
  );
}
export function Switch({
  label,
  items,
  value,
  onChange,
}: {
  label: string;
  items: string[];
  value: number;
  onChange: (v: number) => void;
}) {
  return (
    <div className="switch inline-flex" role="group" aria-label={label}>
      {items.map((x, i) => (
        <button key={x} aria-pressed={i === value} onClick={() => onChange(i)}>
          {x}
        </button>
      ))}
    </div>
  );
}
export function Modal({
  title,
  close,
  children,
}: {
  title: string;
  close: () => void;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const el = ref.current!;
    el.showModal();
    return () => el.close();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-labelledby="modalTitle"
      onCancel={close}
      onClick={(e) => {
        if (e.target === ref.current) close();
      }}
    >
      <div className="dialogContent">
        <div className="flex items-center justify-between gap-3">
          <h2 id="modalTitle">{title}</h2>
          <button className="icon" aria-label="Close" onClick={close}>
            <X />
          </button>
        </div>
        {children}
      </div>
    </dialog>
  );
}
export function Footer({ open }: { open: Open }) {
  return (
    <footer className="wrap flex justify-between flex-wrap gap-3">
      <button onClick={() => open("About the project")}>
        Independent portfolio by <b>{author}</b>
      </button>
      <Links />
    </footer>
  );
}
