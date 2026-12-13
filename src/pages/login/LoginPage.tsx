import styles from "./LoginPage.module.css";

const LoginPage = () => {
  return (
    <div className={styles.login_page}>
      <div className={styles.wrapper}>
        <form className={styles.container}>
          <h1>Авторизация</h1>
          <input type="text" placeholder="Введите логин" />
          <input type="password" placeholder="Введите пароль" />
          <button type="submit">Войти</button>
        </form>
        <img src="/images/rook_right.png" alt="Грач сбоку" />
      </div>
    </div>
  );
};

export default LoginPage;
