import { useState, useCallback } from "react";
import Navbar from "../components/layout/Navbar.jsx";
import Hero from "../components/predictor/Hero.jsx";
import SearchCard from "../components/predictor/SearchCard.jsx";
import ResultsSection from "../components/predictor/ResultsSection.jsx";
import Footer from "../components/layout/Footer.jsx";
import { predict } from "../services/api.js";

/**
 * Home page — Milestone 4: Full backend integration.
 *
 * State machine:
 *   idle    → user hasn't searched yet
 *   loading → /predict call in flight
 *   success → results returned
 *   error   → API call failed
 */
export default function Home() {
  const [loading, setLoading]   = useState(false);
  const [error,   setError]     = useState(null);
  const [results, setResults]   = useState(null);

  const handlePredict = useCallback(async (payload) => {
    setLoading(true);
    setError(null);
    setResults(null);

    // Scroll to results area so user knows something is happening
    setTimeout(() => {
      document.getElementById("results")?.scrollIntoView({ behavior: "smooth" });
    }, 100);

    try {
      const data = await predict(payload);
      setResults(data);
      // Give the results section time to mount before scrolling to it
      setTimeout(() => {
        document.getElementById("results")?.scrollIntoView({ behavior: "smooth" });
      }, 200);
    } catch (err) {
      const msg =
        err?.response?.data?.detail ||
        (err?.response?.status === 404
          ? "No cutoffs found for this combination. Try different filters."
          : "Prediction failed — make sure the backend is running.");
      setError(msg);
    } finally {
      setLoading(false);
    }
  }, []);

  return (
    <div className="flex min-h-screen flex-col">
      <Navbar />
      <main className="flex-1">
        <Hero />
        <SearchCard onSubmit={handlePredict} />
        <ResultsSection loading={loading} error={error} data={results} />
      </main>
      <Footer />
    </div>
  );
}
