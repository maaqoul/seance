"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";

type Sighting = {
  id: string;
  title: string;
  description: string;
  photo_urls: string[];
  address: string | null;
  credibility: number;
};

export default function FeedPage() {
  const [cards, setCards] = useState<Sighting[]>([]);
  const [current, setCurrent] = useState(0);

  useEffect(() => {
    navigator.geolocation.getCurrentPosition(async ({ coords }) => {
      const { data } = await api.get("/feed/swipe", {
        params: { lat: coords.latitude, lng: coords.longitude },
      });
      setCards(data);
    });
  }, []);

  async function handleFelt(id: string) {
    await api.post(`/feed/swipe/${id}/felt`);
    setCurrent((c) => c + 1);
  }

  async function handlePass(id: string) {
    await api.post(`/feed/swipe/${id}/pass`);
    setCurrent((c) => c + 1);
  }

  const card = cards[current];

  if (!card) {
    return (
      <div className="flex min-h-screen items-center justify-center text-mist">
        No more sightings nearby. Check back later.
      </div>
    );
  }

  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-6 px-4">
      <div className="w-full max-w-sm rounded-2xl bg-gray-900 overflow-hidden shadow-xl">
        {card.photo_urls[0] && (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={card.photo_urls[0]} alt={card.title} className="h-72 w-full object-cover" />
        )}
        <div className="p-5 space-y-2">
          <h2 className="text-xl font-semibold">{card.title}</h2>
          <p className="text-sm text-mist line-clamp-3">{card.description}</p>
          {card.address && <p className="text-xs text-gray-500">{card.address}</p>}
          <p className="text-xs text-ghost-500">Credibility: {card.credibility}/100</p>
        </div>
      </div>

      <div className="flex gap-6">
        <button
          onClick={() => handlePass(card.id)}
          className="rounded-full bg-gray-800 px-8 py-3 font-medium hover:bg-gray-700 transition-colors"
        >
          Skip
        </button>
        <button
          onClick={() => handleFelt(card.id)}
          className="rounded-full bg-ghost-600 px-8 py-3 font-medium hover:bg-ghost-500 transition-colors"
        >
          I felt this
        </button>
      </div>
    </div>
  );
}
