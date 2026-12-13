import styles from "./LoginPage.module.css";

const LoginPage = () => {
  return (
    <div className={styles.login_page}>
      <div className={styles.container}>
        <h1 className={styles.title}>Авторизация</h1>
        <form className={styles.form}>
          <label className={styles.field}>
            <span>Логин</span>
            <input type="text" name="login" placeholder="Логин" />
          </label>
          <label className={styles.field}>
            <span>Пароль</span>
            <input type="password" name="password" placeholder="Пароль" />
          </label>
          <button type="submit" className={styles.button}>
            Войти
          </button>
        </form>
      </div>
    </div>
  );
};

export default LoginPage;
