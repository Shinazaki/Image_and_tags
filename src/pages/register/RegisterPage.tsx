import styles from "./RegisterPage.module.css";

const RegisterPage = () => {
  return (
    <div className={styles.register_page}>
      <div className={styles.wrapper}>
        <form className={styles.container}>
          <h1>Регистрация</h1>
          <input type="text" placeholder="Введите логин" />
          <input type="email" placeholder="Введите email" />
          <input type="text" placeholder="Введите Имя" />
          <input type="text" placeholder="Введите Фамилию" />
          <input type="password" placeholder="Введите пароль" />
          <button type="submit">Зарегистрироваться</button>
        </form>
        <img src="/images/rook_right.png" alt="Страница не найдена" />
      </div>
    </div>
  );
};

export default RegisterPage;
