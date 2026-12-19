import type { Metadata } from "next";
import { notFound } from "next/navigation";
import DecisionsClient from "./DecisionsClient";

export const metadata: Metadata = { title: "Decisions · Cosmetics Compliance" };
export const dynamic = "force-dynamic";

/** Local-only review page: it writes decision files, so it does not exist in production. */
export default function DecisionsPage() {
  if (process.env.NODE_ENV === "production") notFound();
  return <DecisionsClient />;
}
