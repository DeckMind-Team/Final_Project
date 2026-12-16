import type { DeckCard } from "../parseDeck";

export interface CardMatch {
  card_id: string;
  name: string;
}

export interface Violation {
  message: string;
}

export interface RecommendationItem {
  card_id: string;
  name: string;
  score: number;
  reason: string;
}

export interface RecommendationResult {
  is_legal: boolean;
  is_valid_partial: boolean;
  main_count: number;
  extra_count: number;
  side_count: number;
  violations: Violation[];
  unknown_cards: string[];
  recommendations: RecommendationItem[];
}

const API_BASE: string = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export async function searchCards(query: string, limit = 10): Promise<CardMatch[]> {
  const res = await fetch(
    `${API_BASE}/cards/search?q=${encodeURIComponent(query)}&limit=${limit}`
  );
  if (!res.ok) throw new Error(`Backend returned ${res.status}`);
  return res.json();
}

export async function getRecommendations(
  cards: DeckCard[],
  topK: number | string
): Promise<RecommendationResult> {
  const res = await fetch(`${API_BASE}/decks/recommendations`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ cards, top_k: Number(topK) || 10 }),
  });
  if (!res.ok) throw new Error(`Backend returned ${res.status}`);
  return res.json();
}

export { API_BASE };
