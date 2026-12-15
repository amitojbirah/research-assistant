import { useState } from 'react';

function Ask({ token, setPage }) {

    const [question, setQuestion] = useState('');
    const [answer, setAnswer] = useState('');
    const [loading, setLoading] = useState(false);


    const handleAsk = async () => {
        setLoading(true);
        try {
            const response = await fetch(`http://localhost:8080/api/papers/ask?question=${question}`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });
            const data = await response.json();
            setAnswer(data.answer);
        } catch (error) {
            console.error('Error asking question:', error);
        } finally {
            setLoading(false);
        }
    };

    return (
    <div className="page">
        <div className="nav">
            <h2>Ask a Question</h2>
            <button onClick={() => setPage('search')}>Go to Search</button>
        </div>
        <div className="search-bar">
            <input
                type="text"
                placeholder="Enter your question..."
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
            />
            <button onClick={handleAsk} disabled={loading}>
                {loading ? 'Asking...' : 'Ask'}
            </button>
        </div>
        {answer && (
            <div className="card">
                <h3>Answer:</h3>
                <p>{answer}</p>
            </div>
        )}
    </div>
);
}

export default Ask;