import { useState, useEffect } from 'react';
import { Volume2 } from 'lucide-react';

const Flashcard = ({ card, onFlip }) => {
  const [flipped, setFlipped] = useState(false);

  // Reset flipped state when card changes
  useEffect(() => {
    setFlipped(false);
  }, [card.id]);

  const handleFlip = () => {
    setFlipped(!flipped);
    if (onFlip && !flipped) {
      onFlip();
    }
  };

  const speak = (e, text, lang) => {
    e.stopPropagation();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = lang;
    window.speechSynthesis.speak(utterance);
  };

  return (
    <div className="flashcard-container" onClick={handleFlip}>
      <div className={`flashcard ${flipped ? 'flipped' : ''}`}>
        {/* Front */}
        <div className="flashcard-face flashcard-front">
          <div className="card-content">
            <span className="badge badge-primary pos-badge">{card.part_of_speech}</span>
            <h2 className="word-main">
              {card.article && <span className="article">{card.article} </span>}
              {card.dutch}
            </h2>
            <button 
              className="audio-btn"
              onClick={(e) => speak(e, card.dutch, 'nl-NL')}
            >
              <Volume2 size={20} />
            </button>
            <div className="hint-text">Click to flip</div>
          </div>
        </div>

        {/* Back */}
        <div className="flashcard-face flashcard-back">
          <div className="card-content">
            <h3 className="translation">{card.english}</h3>
            
            {card.example_nl && (
              <div className="examples">
                <div className="example-item">
                  <p className="nl">{card.example_nl}</p>
                  <p className="en">{card.example_en}</p>
                </div>
              </div>
            )}
            
            <button 
              className="audio-btn"
              onClick={(e) => speak(e, card.dutch, 'nl-NL')}
            >
              <Volume2 size={20} />
            </button>
          </div>
        </div>
      </div>

      <style>{`
        .flashcard-container {
          perspective: 1000px;
          width: 100%;
          max-width: 500px;
          height: 350px;
          margin: 0 auto;
          cursor: pointer;
        }

        .flashcard {
          position: relative;
          width: 100%;
          height: 100%;
          text-align: center;
          transition: transform 0.6s;
          transform-style: preserve-3d;
          box-shadow: var(--shadow-lg);
          border-radius: var(--radius-xl);
        }

        .flashcard.flipped {
          transform: rotateY(180deg);
        }

        .flashcard-face {
          position: absolute;
          width: 100%;
          height: 100%;
          -webkit-backface-visibility: hidden;
          backface-visibility: hidden;
          border-radius: var(--radius-xl);
          background-color: var(--color-surface);
          display: flex;
          flex-direction: column;
          justify-content: center;
          align-items: center;
          padding: var(--space-8);
          border: 1px solid var(--color-border);
        }

        .flashcard-back {
          transform: rotateY(180deg);
          background-color: #FFFAF5; /* Very light orange tint */
        }

        .card-content {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: var(--space-4);
          width: 100%;
        }

        .word-main {
          font-size: 2.5rem;
          font-weight: 700;
          color: var(--color-text);
          margin-bottom: var(--space-4);
        }

        .article {
          font-weight: 400;
          color: var(--color-text-muted);
          font-size: 0.6em;
          vertical-align: middle;
        }

        .translation {
          font-size: 1.75rem;
          font-weight: 600;
          color: var(--color-primary);
          margin-bottom: var(--space-4);
        }

        .pos-badge {
          position: absolute;
          top: var(--space-6);
          right: var(--space-6);
          text-transform: uppercase;
          letter-spacing: 0.05em;
        }

        .examples {
          text-align: left;
          width: 100%;
          margin-top: var(--space-4);
          padding-top: var(--space-4);
          border-top: 1px solid var(--color-border);
        }

        .example-item {
          margin-bottom: var(--space-2);
        }

        .example-item .nl {
          font-weight: 500;
          font-style: italic;
          color: var(--color-text);
        }

        .example-item .en {
          color: var(--color-text-muted);
          font-size: 0.9em;
        }

        .audio-btn {
          color: var(--color-text-muted);
          transition: color 0.2s;
          padding: var(--space-2);
          border-radius: 50%;
        }

        .audio-btn:hover {
          color: var(--color-primary);
          background-color: rgba(0,0,0,0.05);
        }
        
        .hint-text {
          position: absolute;
          bottom: var(--space-6);
          color: var(--color-text-muted);
          font-size: 0.875rem;
          opacity: 0.7;
        }
      `}</style>
    </div>
  );
};

export default Flashcard;
