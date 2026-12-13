import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { getAuthErrorMessage, loginUser } from "../../api/auth";
import { useAuth } from "../../auth/AuthContext";
import styles from "./LoginPage.module.css";

const LoginPage = () => {
  const navigate = useNavigate();
  const { signIn } = useAuth();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);

    const normalizedUsername = username.trim();
    if (!normalizedUsername) {
      setError("Введите логин");
      return;
    }

    setIsLoading(true);

    try {
      await loginUser({ username: normalizedUsername, password });
      signIn(normalizedUsername);
      navigate("/");
    } catch (err) {
      setError(getAuthErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.login_page}>
      <div className={styles.wrapper}>
        <form className={styles.container} onSubmit={handleSubmit}>
          <h1>Авторизация</h1>

          <input
            type="text"
            placeholder="Введите логин"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            minLength={3}
            maxLength={32}
            autoComplete="username"
            required
          />
          <input
            type="password"
            placeholder="Введите пароль"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            minLength={8}
            maxLength={32}
            autoComplete="current-password"
            required
          />
          {error && <p className={styles.errorMessage}>{error}</p>}
          <button type="submit" disabled={isLoading}>
            {isLoading ? "Вход..." : "Войти"}
          </button>
        </form>
        <img src="/images/rook_right.png" alt="Грач сбоку" />
      </div>
    </div>
  );
};

export default LoginPage;
