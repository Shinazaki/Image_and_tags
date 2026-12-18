import styles from "./Header.module.css";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../../../auth/AuthContext";
import { useEffect, useState } from "react";
import type { FormEvent } from "react";

const MAX_QUERY_LENGTH = 128;

const getUrlQuery = (pathname: string, search: string) =>
  pathname === "/"
    ? (new URLSearchParams(search).get("q") ?? "").slice(0, MAX_QUERY_LENGTH)
    : "";

export const Header = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { user, signOut } = useAuth();

  const urlQuery = getUrlQuery(location.pathname, location.search);
  const [query, setQuery] = useState(urlQuery);

  useEffect(() => {
    setQuery(urlQuery);
  }, [urlQuery]);

  const handleSearchSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    const trimmedQuery = query.trim().slice(0, MAX_QUERY_LENGTH);
    const nextParams = new URLSearchParams(
      location.pathname === "/" ? location.search : "",
    );

    if (trimmedQuery) {
      nextParams.set("q", trimmedQuery);
    } else {
      nextParams.delete("q");
    }

    const nextSearch = nextParams.toString();
    navigate(nextSearch ? `/?${nextSearch}` : "/");
  };

  const handleClearSearch = () => {
    setQuery("");

    if (location.pathname !== "/") {
      return;
    }

    const nextParams = new URLSearchParams(location.search);
    nextParams.delete("q");

    const nextSearch = nextParams.toString();
    navigate(nextSearch ? `/?${nextSearch}` : "/");
  };

  const handleLogout = async () => {
    await signOut();
    navigate("/");
  };

  return (
    <header className={styles.header}>
      <Link to="/" className={styles.header_info} aria-label="На главную">
        <img src="/icons/logo.svg" alt="" />
        <h1>Подслушано РАФ</h1>
      </Link>
      <div className={styles.main_section}>
        <form
          className={styles.search_section}
          role="search"
          onSubmit={handleSearchSubmit}
        >
          <button
            type="submit"
            className={styles.search_button}
            aria-label="Найти"
          >
            <img src="/icons/search_icon.svg" alt="" />
          </button>
          <input
            type="text"
            placeholder="Введите запрос"
            aria-label="Поиск по постам"
            value={query}
            maxLength={MAX_QUERY_LENGTH}
            onChange={(event) => setQuery(event.target.value)}
          />
          {query && (
            <button
              type="button"
              className={styles.clear_button}
              aria-label="Очистить поиск"
              onClick={handleClearSearch}
            >
              ×
            </button>
          )}
        </form>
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
            Войти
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
