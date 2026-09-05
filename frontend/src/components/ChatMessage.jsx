import { motion } from 'framer-motion';
import './ChatMessage.css';

export default function ChatMessage({ type, text }) {
  const isUser = type === 'user';

  return (
    <motion.div
      className={`chat-message chat-message--${isUser ? 'user' : 'ai'}`}
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: [0.16, 1, 0.3, 1] }}
    >
      <div className={`chat-avatar chat-avatar--${isUser ? 'user' : 'ai'}`}>
        {isUser ? 'You' : 'S'}
      </div>
      <div className={`chat-bubble chat-bubble--${isUser ? 'user' : 'ai'}`}>
        {text}
      </div>
    </motion.div>
  );
}
