import Link from "next/link";

export default function Navbar() {
  return (
    <nav className="fixed top-0 inset-x-0 z-10 flex items-center justify-between px-6 py-4 bg-gray-950/80 backdrop-blur border-b border-gray-800">
      <Link href="/" className="text-xl font-bold text-ghost-500 tracking-tight">
        Séance
      </Link>
      <div className="flex items-center gap-6 text-sm text-mist">
        <Link href="/feed" className="hover:text-white transition-colors">Feed</Link>
        <Link href="/sightings" className="hover:text-white transition-colors">Sightings</Link>
        <Link href="/entities" className="hover:text-white transition-colors">Entities</Link>
        <Link href="/matches" className="hover:text-white transition-colors">Matches</Link>
      </div>
    </nav>
  );
}
