import { useState } from 'react';

function Login({ setToken }) {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const [isRegister, setIsRegister] = useState(false);

    const handleSubmit = async (e) => {
        e.preventDefault();
        const url = isRegister
            ? 'http://localhost:8080/api/auth/register'
            : 'http://localhost:8080/api/auth/login';
        try {
            const response = await fetch(url, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, password })
            });
            if (!response.ok) {
                const errorData = await response.json();
                setError(errorData.message || 'Something failed');
            } else {
                const data = await response.json();
                setToken(data.token);
            }
        } catch (err) {
            setError('Something went wrong');
        }
    };

    return (
        <div className="card">
            <h2>{isRegister ? 'Register' : 'Login'}</h2>
            <input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="Email" />
            <input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="Password" />
            <button onClick={handleSubmit}>{isRegister ? 'Register' : 'Login'}</button>
            <button onClick={() => setIsRegister(!isRegister)}>
                {isRegister ? 'Already have an account? Login' : 'No account? Register'}
            </button>
            {error && <p>{error}</p>}
        </div>
    );
}

export default Login;