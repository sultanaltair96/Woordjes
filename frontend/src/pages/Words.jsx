import { useState, useEffect } from 'react';
import { Search, Filter, ChevronLeft, ChevronRight } from 'lucide-react';
import { api } from '../api/api';
import styles from './Words.module.css';

export default function Words() {
  const [words, setWords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    pos: '',
    freq_min: '',
    freq_max: '',
    search: ''
  });
  const [page, setPage] = useState(0);
  const limit = 50;

  const fetchWords = async () => {
    setLoading(true);
    try {
      const params = {
        limit,
        offset: page * limit,
        ...filters
      };
      // Remove empty filters
      Object.keys(params).forEach(key => !params[key] && delete params[key]);
      
      const data = await api.cards.words(params);
      setWords(Array.isArray(data) ? data : []);
    } catch (error) {
      console.error("Failed to fetch words", error);
      setWords([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const timer = setTimeout(() => {
        fetchWords();
    }, 300);
    return () => clearTimeout(timer);
  }, [page, filters]);

  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters(prev => ({ ...prev, [name]: value }));
    setPage(0);
  };

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h1 className={styles.title}>Word List</h1>
      </div>

      <div className={styles.filters}>
        <div className={styles.filterGroup}>
          <div style={{position: 'relative', display: 'flex', alignItems: 'center'}}>
            <Search size={16} style={{position: 'absolute', left: '10px', color: '#9CA3AF'}} />
            <input
              type="text"
              name="search"
              placeholder="Search words..."
              className={styles.searchInput}
              style={{paddingLeft: '34px'}}
              value={filters.search}
              onChange={handleFilterChange}
            />
          </div>
        </div>

        <div className={styles.filterGroup}>
          <Filter size={16} color="#6B7280" />
          <select 
            name="pos" 
            className={styles.selectInput}
            value={filters.pos}
            onChange={handleFilterChange}
          >
            <option value="">All Parts of Speech</option>
            <option value="noun">Noun</option>
            <option value="verb">Verb</option>
            <option value="adjective">Adjective</option>
            <option value="adverb">Adverb</option>
            <option value="preposition">Preposition</option>
            <option value="pronoun">Pronoun</option>
            <option value="conjunction">Conjunction</option>
          </select>
        </div>

        <div className={styles.filterGroup}>
           <select 
             name="freq_range" 
             className={styles.selectInput}
             onChange={(e) => {
                const val = e.target.value;
                if (!val) {
                    setFilters(prev => ({...prev, freq_min: '', freq_max: ''}));
                } else {
                    const [min, max] = val.split('-');
                    setFilters(prev => ({...prev, freq_min: min, freq_max: max}));
                }
                setPage(0);
             }}
           >
             <option value="">All Frequencies</option>
             <option value="1-500">Top 500</option>
             <option value="501-1000">501 - 1000</option>
             <option value="1001-2000">1001 - 2000</option>
           </select>
        </div>
      </div>

      <div className={styles.tableContainer}>
        <table className={styles.table}>
          <thead>
            <tr>
              <th style={{width: '80px'}}>Rank</th>
              <th>Dutch</th>
              <th>English</th>
              <th>Part of Speech</th>
              <th>Example</th>
            </tr>
          </thead>
          <tbody>
            {loading ? (
                <tr><td colSpan="5" style={{textAlign: 'center', padding: '2rem'}}>Loading...</td></tr>
            ) : words.length === 0 ? (
                <tr><td colSpan="5" style={{textAlign: 'center', padding: '2rem'}}>No words found</td></tr>
            ) : (
                words.map((word) => (
                <tr key={word.id}>
                    <td><span style={{color: '#6B7280'}}>#{word.rank}</span></td>
                    <td style={{fontWeight: 500}}>
                        {word.article && <span style={{color: '#9CA3AF', marginRight: '4px'}}>{word.article}</span>}
                        {word.dutch}
                    </td>
                    <td>{word.english}</td>
                    <td><span className={styles.badge}>{word.pos}</span></td>
                    <td style={{color: '#6B7280', fontSize: '14px', maxWidth: '300px', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>
                        {word.example_dutch}
                    </td>
                </tr>
                ))
            )}
          </tbody>
        </table>
      </div>

      <div className={styles.pagination}>
        <button 
            className={styles.pageBtn} 
            disabled={page === 0}
            onClick={() => setPage(p => Math.max(0, p - 1))}
        >
            <ChevronLeft size={16} />
        </button>
        <span style={{display: 'flex', alignItems: 'center', padding: '0 1rem', fontSize: '14px', color: '#6B7280'}}>
            Page {page + 1}
        </span>
        <button 
            className={styles.pageBtn} 
            disabled={words.length < limit}
            onClick={() => setPage(p => p + 1)}
        >
            <ChevronRight size={16} />
        </button>
      </div>
    </div>
  );
}
