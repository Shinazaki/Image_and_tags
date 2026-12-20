import {isAxiosError} from "axios";
import {useEffect, useState, type FormEvent} from "react";
import {useNavigate} from "react-router-dom";
import {
  getAuthErrorMessage,
  registerUser,
  resendVerificationEmail,
} from "../../api/auth";
import styles from "./RegisterPage.module.css";

const RegisterPage = () => {
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [repeatPassword, setRepeatPassword] = useState("");
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [surname, setSurname] = useState("");

  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [isResending, setIsResending] = useState(false);
  const [hasSent, setHasSent] = useState(false);
  const [cooldown, setCooldown] = useState(0);

  useEffect(() => {
    if (cooldown <= 0) return;

    const timer = window.setTimeout(() => {
      setCooldown((prev) => Math.max(prev - 1, 0));
    }, 1000);

    return () => window.clearTimeout(timer);
  }, [cooldown]);

  const handleResend = async () => {
    setError(null);
    setIsResending(true);

    try {
      await resendVerificationEmail(email.trim());
      setSuccessMessage("Письмо с подтверждением отправлено на вашу почту!");
      setCooldown(30);
    } catch (err) {
      if (isAxiosError(err) && err.response?.status === 429) {
        setError("Письмо уже отправлено, попробуйте позже");
      } else {
        setError(getAuthErrorMessage(err));
      }
    } finally {
      setIsResending(false);
    }
  };

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);
    setSuccessMessage("");

    if (password !== repeatPassword) {
      setError("Пароли не совпадают");
      return;
    }

    if (!email.startsWith("rct.") || !email.endsWith("@bsu.by")) {
      setError("Почта должна начинаться с rct. и заканчиваться @bsu.by");
      return;
    }

    setIsLoading(true);

    try {
      await registerUser({
        username: username.trim(),
        email: email.trim(),
        name: name.trim(),
        surname: surname.trim(),
        password,
      });
      setSuccessMessage("Письмо с подтверждением отправлено на вашу почту!");
      setHasSent(true);
      setCooldown(30);

    } catch (err) {
      setError(getAuthErrorMessage(err));
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.register_page}>
      <div className={styles.wrapper}>
        <form className={styles.container} onSubmit={handleSubmit}>
          <h1>Регистрация</h1>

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
            type="email"
            placeholder="Введите email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            maxLength={32}
            autoComplete="email"
            required
          />
          <input
            type="text"
            placeholder="Введите Имя"
            value={name}
            onChange={(e) => setName(e.target.value)}
            minLength={2}
            maxLength={32}
            autoComplete="given-name"
            required
          />
          <input
            type="text"
            placeholder="Введите Фамилию"
            value={surname}
            onChange={(e) => setSurname(e.target.value)}
            minLength={3}
            maxLength={32}
            autoComplete="family-name"
            required
          />
          <input
            type="password"
            placeholder="Введите пароль"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            minLength={8}
            maxLength={32}
            autoComplete="new-password"
            required
          />
          <input
            type="password"
            placeholder="Повторите пароль"
            value={repeatPassword}
            onChange={(e) => setRepeatPassword(e.target.value)}
            minLength={8}
            maxLength={32}
            autoComplete="new-password"
            required
          />
          {error && <p className={styles.errorMessage}>{error}</p>}
          {successMessage && (
            <p className={styles.successMessage}>{successMessage}</p>
          )}
          {hasSent && cooldown > 0 && (
            <p className={styles.cooldownMessage}>
              Отправить еще раз через {cooldown} сек
            </p>
          )}
          {hasSent ? (
            <button type="button" onClick={handleResend} disabled={isResending}>
              {isResending ? "Отправка..." : "Отправить письмо еще раз"}
            </button>
          ) : (
            <button type="submit" disabled={isLoading}>
              {isLoading ? "Регистрация..." : "Зарегистрироваться"}
            </button>
          )}
        </form>
        <img src="/images/rook_right.png" alt="Rook left"/>
      </div>
    </div>
  );
};

export default RegisterPage;
