import { useState, useEffect, useCallback } from 'react';
import { useSearchParams, useNavigate } from 'react-router-dom';
import { CheckCircle, ArrowLeft } from 'lucide-react';
import { api } from '../api/api';
import styles from './Study.module.css';

export default function Study() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [cards, setCards] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isFlipped, setIsFlipped] = useState(false);
  const [loading, setLoading] = useState(true);
  const [completed, setCompleted] = useState(false);
  const [sessionStats, setSessionStats] = useState({ again: 0, hard: 0, good: 0, easy: 0 });

  useEffect(() => {
    const fetchCards = async () => {
      try {
        const mode = searchParams.get('mode') || 'mixed';
        const limit = 20;
        // Mock params based on mode
        const params = { mode, limit };
        if (mode === 'difficult') {
            // backend handles logic, just pass mode
        }
        
        const data = await api.cards.study(params);
        setCards(Array.isArray(data) ? data : []);
      } catch (error) {
        console.error("Failed to fetch cards", error);
        setCards([]);
      } finally {
        setLoading(false);
      }
    };
    fetchCards();
  }, [searchParams]);

  const handleFlip = () => {
    if (!completed) setIsFlipped(!isFlipped);
  };

  const handleRate = async (quality) => {
    if (!isFlipped) return;

    const currentCard = cards[currentIndex];
    
    // Update stats
    const qualityMap = { 1: 'again', 2: 'hard', 3: 'good', 4: 'easy' };
    setSessionStats(prev => ({ ...prev, [qualityMap[quality]]: prev[qualityMap[quality]] + 1 }));

    try {
      await api.cards.review(currentCard.id, quality);
    } catch (error) {
      console.error("Failed to review card", error);
    }

    if (currentIndex < cards.length - 1) {
      setIsFlipped(false);
      setTimeout(() => setCurrentIndex(prev => prev + 1), 150); // slight delay for animation
    } else {
      setCompleted(true);
    }
  };

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (loading || completed) return;

      if (e.code === 'Space') {
        e.preventDefault();
        handleFlip();
      } else if (isFlipped) {
        if (e.key === '1') handleRate(1);
        if (e.key === '2') handleRate(2);
        if (e.key === '3') handleRate(3);
        if (e.key === '4') handleRate(4);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [loading, completed, isFlipped, currentIndex, cards]);

  if (loading) return <div style={{padding: '2rem', textAlign: 'center'}}>Loading cards...</div>;

  if (!loading && cards.length === 0) {
    return (
      <div className={styles.container}>
         <div className={styles.summaryContainer}>
            <h2>No cards found</h2>
            <p>You're all caught up for this mode!</p>
            <button className="btn btn-primary" onClick={() => navigate('/')} style={{marginTop: '1rem'}}>
              Back to Dashboard
            </button>
         </div>
      </div>
    );
  }

  if (completed) {
    return (
      <div className={styles.container}>
        <div className={styles.summaryContainer}>
          <CheckCircle size={48} color="var(--color-success)" style={{ margin: '0 auto 1rem' }} />
          <h2>Session Complete!</h2>
          <p>You reviewed {cards.length} cards.</p>
          
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', margin: '2rem 0', textAlign: 'left' }}>
            <div>Again: {sessionStats.again}</div>
            <div>Hard: {sessionStats.hard}</div>
            <div>Good: {sessionStats.good}</div>
            <div>Easy: {sessionStats.easy}</div>
          </div>

          <button className="btn btn-primary" onClick={() => navigate('/')}>
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  const currentCard = cards[currentIndex];

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <button onClick={() => navigate('/')} style={{ display: 'flex', alignItems: 'center', gap: '5px', color: 'inherit' }}>
          <ArrowLeft size={16} /> Quit
        </button>
        <span>Card {currentIndex + 1} of {cards.length}</span>
      </div>

      <div className={styles.cardContainer} onClick={handleFlip}>
        <div className={`${styles.card} ${isFlipped ? styles.flipped : ''}`}>
          
          <div className={styles.cardFace}>
            <div className={styles.meta}>
              {currentCard.article && <span className={styles.badge}>{currentCard.article}</span>}
              <span className={styles.badge}>{currentCard.pos}</span>
              <span className={styles.badge}>#{currentCard.rank}</span>
            </div>
            <div className={styles.word}>{currentCard.dutch}</div>
            <div style={{color: 'var(--color-text-muted)', fontSize: '0.9rem', marginTop: '1rem'}}>
                Click or Space to flip
            </div>
          </div>

          <div className={`${styles.cardFace} ${styles.cardBack}`}>
            <div className={styles.translation}>{currentCard.english}</div>
            
            {(currentCard.example_dutch || currentCard.example_english) && (
              <div className={styles.example}>
                <div className={styles.exampleOriginal}>{currentCard.example_dutch}</div>
                <div className={styles.exampleTranslation}>{currentCard.example_english}</div>
              </div>
            )}
          </div>

        </div>
      </div>

      <div className={styles.controls}>
        {!isFlipped ? (
           <button 
             className="btn btn-primary" 
             onClick={handleFlip}
             style={{ width: '100%', maxWidth: '200px' }}
           >
             Show Answer <span style={{opacity: 0.7, marginLeft: '8px', fontSize: '12px'}}>[Space]</span>
           </button>
        ) : (
          <>
            <button className={`${styles.ratingBtn} ${styles.ratingAgain}`} onClick={() => handleRate(1)}>
              Again
              <span className={styles.shortcut}>1</span>
            </button>
            <button className={`${styles.ratingBtn} ${styles.ratingHard}`} onClick={() => handleRate(2)}>
              Hard
              <span className={styles.shortcut}>2</span>
            </button>
            <button className={`${styles.ratingBtn} ${styles.ratingGood}`} onClick={() => handleRate(3)}>
              Good
              <span className={styles.shortcut}>3</span>
            </button>
            <button className={`${styles.ratingBtn} ${styles.ratingEasy}`} onClick={() => handleRate(4)}>
              Easy
              <span className={styles.shortcut}>4</span>
            </button>
          </>
        )}
      </div>
    </div>
  );
}
