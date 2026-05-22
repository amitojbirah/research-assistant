import { useState } from 'react';

function Search({ token, setPage }) {

    const [query, setQuery] = useState('');
    const [papers, setPapers] = useState([]);
    const [loading, setLoading] = useState(false);

    // TODO 4: create async function "handleSearch" that:
    //         - sets loading to true
    //         - calls GET http://localhost:8080/api/papers/search?query={query}
    //         - with Authorization: Bearer {token} header
    //         - sets papers to the response data
    //         - sets loading to false
    const handleSearch = async () => {
        console.log("Token:", token);
        setLoading(true);
        try {
            const response = await fetch(`http://localhost:8080/api/papers/search?query=${query}`, {
                headers: { 'Authorization': `Bearer ${token}` }
            });
            const data = await response.json();
            setPapers(data);
        } catch (error) {
            console.error('Error searching papers:', error);
        } finally {
            setLoading(false);
        }
    };
    return (
    <div className="page">
        <div className="nav">
            <h2>Search Papers</h2>
            <button onClick={() => setPage('ask')}>Go to Ask</button>
        </div>
        <div className="search-bar">
            <input
                type="text"
                placeholder="Enter search query..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
            />
            <button onClick={handleSearch} disabled={loading}>
                {loading ? 'Searching...' : 'Search'}
            </button>
        </div>
        <div className="papers-list">
            {papers.map((paper) => (
                <div className="card" key={paper.id}>
                    <h3>{paper.title}</h3>
                    <p>{paper.summary}</p>
                </div>
            ))}
        </div>
    </div>
);
}

export default Search;