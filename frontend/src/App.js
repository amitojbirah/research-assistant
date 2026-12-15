import { useState } from 'react';
import './App.css';
import Login from './Login';
import Search from './Search';
import Ask from './Ask';
function App() {

  const [token, setToken] = useState('');
  const [page, setPage] = useState('search');
  return (
    <div className="container">
     

       {!token && <Login setToken={setToken} />}
      {token && page === 'search' && <Search token={token} setPage={setPage} />}
      {token && page === 'ask' && <Ask token={token} setPage={setPage} />}
    </div>
  );
}

export default App;