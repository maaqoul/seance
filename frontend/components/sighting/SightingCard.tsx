import Link from "next/link";
import { clsx } from "clsx";

type Props = {
  id: string;
  title: string;
  description: string;
  photo_urls: string[];
  address: string | null;
  credibility: number;
  className?: string;
};

export default function SightingCard({
  id,
  title,
  description,
  photo_urls,
  address,
  credibility,
  className,
}: Props) {
  return (
    <Link
      href={`/sightings/${id}`}
      className={clsx(
        "block rounded-2xl bg-gray-900 overflow-hidden shadow hover:ring-1 hover:ring-ghost-500 transition",
        className
      )}
    >
      {photo_urls[0] && (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={photo_urls[0]} alt={title} className="h-48 w-full object-cover" />
      )}
      <div className="p-4 space-y-1">
        <h3 className="font-semibold text-white line-clamp-1">{title}</h3>
        <p className="text-sm text-mist line-clamp-2">{description}</p>
        <div className="flex items-center justify-between pt-1">
          {address && <span className="text-xs text-gray-500">{address}</span>}
          <span className="text-xs text-ghost-500 ml-auto">
            {credibility}/100 credibility
          </span>
        </div>
      </div>
    </Link>
  );
}
