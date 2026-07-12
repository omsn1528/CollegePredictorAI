import { Routes, Route } from "react-router-dom";
import { MotionConfig } from "framer-motion";
import Home from "./pages/Home.jsx";

/*
 * MotionConfig reducedMotion="user" makes every motion.* component in the
 * tree respect the OS "Reduce Motion" preference automatically.
 * Home is imported normally — lazy loading the landing page only adds
 * a flash of nothing on first load with zero bundle-size benefit.
 */
export default function App() {
  return (
    <MotionConfig reducedMotion="user">
      <Routes>
        <Route path="/" element={<Home />} />
      </Routes>
    </MotionConfig>
  );
}