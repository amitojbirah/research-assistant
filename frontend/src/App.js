import { useState } from 'react';
import './App.css';
import Login from './Login';
import Search from './Search';
import Ask from './Ask';
function App() {

  // TODO 1: create a state variable called "token" with initial value ''
  // TODO 2: create a state variable called "page" with initial value 'login'
  //         (this controls which page to show: 'login', 'search', 'ask')

  // TODO 3: if there's no token, show the Login component
  //         if there is a token, show either Search or Ask based on "page"
  //         Hint: use conditional rendering with &&
  //         Example: {!token && <Login />}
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