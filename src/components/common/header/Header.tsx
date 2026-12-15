import styles from "./Header.module.css";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../../../auth/AuthContext";

export const Header = () => {
  const navigate = useNavigate();
  const { user, signOut } = useAuth();

  const handleLogout = async () => {
    await signOut();
    navigate("/");
  };

  return (
    <header className={styles.header}>
      <div className={styles.header_info}>
        <img src="/icons/logo.svg" alt="logo" />
        <h1>
          <a href="/">Подслушано РАФ</a>
        </h1>
      </div>
      <div className={styles.main_section}>
        <div className={styles.search_section}>
          <img src="/icons/search_icon.svg" alt="search icon"></img>
          <input type="text" placeholder="Введите запрос"></input>
        </div>
      </div>
      {user ? (
        <div className={styles.auth_section}>
          <Link
            to="/account"
            className={styles.user_name}
            title={`Личный кабинет: ${user.username}`}
          >
            {user.username}
          </Link>
          <button type="button" onClick={handleLogout}>
            Выйти
          </button>
        </div>
      ) : (
        <div className={styles.auth_section}>
          <button
            type="button"
            className={styles.btn_login}
            onClick={() => navigate("/login")}
          >
            Авторизоваться
          </button>
          <button
            type="button"
            className={styles.btn_register}
            onClick={() => navigate("/register")}
          >
            Регистрация
          </button>
        </div>
      )}
    </header>
  );
};
