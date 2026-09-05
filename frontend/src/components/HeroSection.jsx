import { motion } from 'framer-motion';
import './HeroSection.css';

export default function HeroSection({ children }) {
  return (
    <section className="hero">
      <motion.h1
        className="hero-headline"
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
      >
        Tell us what you need.
        <br />
        <span className="hero-headline-accent">We'll find the best deal.</span>
      </motion.h1>

      <motion.p
        className="hero-subtitle"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, delay: 0.15, ease: [0.16, 1, 0.3, 1] }}
      >
        One prompt. Multiple sellers. Better prices.
        <br />
        Your AI handles the search, comparison, and negotiation.
      </motion.p>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, delay: 0.3, ease: [0.16, 1, 0.3, 1] }}
        style={{ width: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center' }}
      >
        {children}
      </motion.div>
    </section>
  );
}
