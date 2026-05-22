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
        <div>
            <h2>Search Papers</h2>
            <button onClick={() => setPage('ask')}>Go to Ask</button>

            {/* TODO 5: add an input for query and a Search button */}
            <input
                type="text"
                placeholder="Enter search query..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
            />
            <button onClick={handleSearch} disabled={loading}>
                {loading ? 'Searching...' : 'Search'}
            </button>

            {/* TODO 7: map through papers and display each paper's title and summary */}
            {papers.map((paper) => (
                <div key={paper.id}>
                    <h3>{paper.title}</h3>
                    <p>{paper.summary}</p>
                </div>
            ))}
        </div>
    );
}

export default Search;