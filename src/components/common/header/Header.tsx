import React from "react";
import styles from "./Header.module.css";
import { useNavigate } from "react-router-dom";

export const Header = () => {
  const navigate = useNavigate();

  return (
    <header className={styles.header}>
      <div className={styles.header_info}>
        <img src="/icons/logo.svg" alt="logo" />
        <h1>Подслушано РАФ</h1>
      </div>
      <div className={styles.main_section}>
        <div className={styles.search_section}>
          <img src="/icons/search_icon.svg" alt="search icon"></img>
          <input type="text" placeholder="Введите запрос"></input>
        </div>
        <button onClick={() => navigate("/")}>Главная</button>
      </div>
      <div className={styles.auth_section}>
        <button className={styles.btn_login} onClick={() => navigate("/login")}>
          Авторизоваться
        </button>
        <button
          className={styles.btn_register}
          onClick={() => navigate("/register")}
        >
          Регистрация
        </button>
      </div>
    </header>
  );
};
