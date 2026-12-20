import {
  useEffect,
  useRef,
  useState,
  type ChangeEvent, FormEvent,
} from "react";
import {Link, useNavigate} from "react-router-dom";
import styles from "./AccountPage.module.css";
import {useAuth} from "../../auth/AuthContext.tsx";
import {changePassword, type CurrentUser} from "../../api/auth.ts";
import {
  deleteAvatar,
  getCurrentUser,
  updateUserInfo,
  uploadAvatar,
} from "../../api/profile.ts";
import {getRequestErrorMessage} from "../../api/errors.ts";

const MAX_AVATAR_SIZE = 5 * 1024 * 1024; // 5 MB
const ALLOWED_TYPES = ["image/jpeg", "image/png", "image/webp", "image/gif"];

export const AccountPage = () => {
  const {user, signOut} = useAuth();
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [name, setName] = useState("");
  const [surname, setSurname] = useState("");
  const [avatarUrl, setAvatarUrl] = useState<string | null>(null);
  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [changeInfoError, setChangeInfoError] = useState<string | null>(null);
  const [successChangeInfo, setSuccessChangeInfo] = useState<string | null>(null);
  const [changePasswordError, setChangePasswordError] = useState<string | null>(null);
  const [successChangePassword, setSuccessChangePassword] = useState<string | null>(null);
  const [isChangingPassword, setIsChangingPassword] = useState(false);
  const [isSavingProfile, setIsSavingProfile] = useState(false);
  const [currentUser, setCurrentUser] = useState<CurrentUser | null>(null);
  const [isLoadingUser, setIsLoadingUser] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  // --- аватар ---
  const [avatarError, setAvatarError] = useState<string | null>(null);
  const [successAvatar, setSuccessAvatar] = useState<string | null>(null);
  const [isUploadingAvatar, setIsUploadingAvatar] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!user) {
      setCurrentUser(null);
      setLoadError(null);
      setIsLoadingUser(false);
      return;
    }

    let cancelled = false;
    setIsLoadingUser(true);
    setLoadError(null);

    getCurrentUser()
      .then((me) => {
        if (!cancelled) {
          setCurrentUser(me);
          setUsername(me.username);
          setName(me.name ?? "");
          setSurname(me.surname ?? "");
          setAvatarUrl(me.avatar_url?.trim() ? me.avatar_url.trim() : null);
        }
      })
      .catch((error) => {
        if (!cancelled) {
          setCurrentUser(null);
          setLoadError(getRequestErrorMessage(error));
        }
      })
      .finally(() => {
        if (!cancelled) setIsLoadingUser(false);
      });

    return () => {
      cancelled = true;
    };
  }, [user]);

  useEffect(() => {
    if (!isLoadingUser && !currentUser && !loadError) {
      navigate("/login", {replace: true});
    }
  }, [isLoadingUser, currentUser, loadError, navigate]);

  if (isLoadingUser) {
    return <main className={styles.accountPage}>Загрузка...</main>;
  }

  if (loadError) {
    return (
      <main className={styles.accountPage}>
        <p className={styles.error}>{loadError}</p>
      </main>
    );
  }

  if (!currentUser) return null;

  const handleSaveProfile = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setChangeInfoError(null);
    setSuccessChangeInfo(null);

    const trimmedName = name.trim();
    const trimmedSurname = surname.trim();

    if (!trimmedName && !trimmedSurname) {
      setChangeInfoError("Заполните хотя бы одно поле");
      return;
    }

    const isNameChanged = trimmedName !== (currentUser.name ?? "").trim();
    const isSurnameChanged = trimmedSurname !== (currentUser.surname ?? "").trim();

    if (!isNameChanged && !isSurnameChanged) {
      return;
    }

    setIsSavingProfile(true);
    try {
      const updated = await updateUserInfo({
        name: trimmedName,
        surname: trimmedSurname,
      });

      setCurrentUser(updated);
      setName(updated.name ?? "");
      setSurname(updated.surname ?? "");

      setSuccessChangeInfo("Данные успешно сохранены");
    } catch (error) {
      setChangeInfoError(
        error instanceof Error ? error.message : "Не удалось сохранить профиль"
      );
    } finally {
      setIsSavingProfile(false);
    }
  };

  const handleChangePassword = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setChangePasswordError(null);
    setSuccessChangePassword(null);

    if (!oldPassword || !newPassword) {
      setChangePasswordError("Заполните оба поля");
      return;
    }

    if (oldPassword === newPassword) {
      setChangePasswordError("Пароли совпадают");
      return;
    }

    if (newPassword.length < 8) {
      setChangePasswordError("Новый пароль должен быть не короче 8 символов");
      return;
    }

    setIsChangingPassword(true);

    try {
      await changePassword({oldPassword, newPassword});
      setOldPassword("");
      setNewPassword("");
      setSuccessChangePassword("Пароль успешно изменён");

      setTimeout(() => {
        signOut();
        navigate("/", {replace: true});
      }, 1000);
    } catch (error) {
      if (error instanceof Error) {
        setChangePasswordError(error.message || "Не удалось изменить пароль");
      } else {
        setChangePasswordError("Не удалось изменить пароль");
      }
    } finally {
      setIsChangingPassword(false);
    }
  };

  const handleAvatarSelect = async (e: ChangeEvent<HTMLInputElement>) => {
    setAvatarError(null);
    setSuccessAvatar(null);

    const file = e.target.files?.[0];
    if (!file) return;

    if (!ALLOWED_TYPES.includes(file.type)) {
      setAvatarError("Поддерживаются только JPG, PNG, WEBP, GIF");
      e.target.value = "";
      return;
    }

    if (file.size > MAX_AVATAR_SIZE) {
      setAvatarError("Файл слишком большой (максимум 5 МБ)");
      e.target.value = "";
      return;
    }

    setIsUploadingAvatar(true);
    try {
      const updated = await uploadAvatar(file);

      setCurrentUser(updated);
      setAvatarUrl(updated.avatar_url?.trim() ? updated.avatar_url.trim() : null);

      setSuccessAvatar("Аватар успешно обновлён");
    } catch (error) {
      setAvatarError(
        error instanceof Error ? error.message : "Не удалось загрузить аватар"
      );
    } finally {
      setIsUploadingAvatar(false);
      e.target.value = "";
    }
  };

  const handleAvatarDelete = async () => {
    setAvatarError(null);
    setSuccessAvatar(null);

    try {
      const updated = await deleteAvatar();

      setCurrentUser(updated);
      setAvatarUrl(null);

      setSuccessAvatar("Аватар успешно удален");
    } catch (error) {
      setAvatarError(
        error instanceof Error ? error.message : "Не удалось удалить аватар"
      );
    }
  };

  const displayedAvatar = avatarUrl ?? "/images/rook_left.png";

  return (
    <main className={styles.accountPage}>
      <div className={styles.contentWrapper}>
        <div className={styles.info}>
          <label className={styles.avatarLabel}>
            <img
              className={styles.avatar}
              src={displayedAvatar}
              alt="avatar"
            />
            <span className={styles.avatarOverlay}>
              {isUploadingAvatar ? "Загрузка..." : "Изменить"}
            </span>
            <input
              ref={fileInputRef}
              className={styles.avatarInput}
              type="file"
              accept="image/jpeg,image/png,image/webp,image/gif"
              onChange={handleAvatarSelect}
              disabled={isUploadingAvatar}
            />
          </label>
          {avatarUrl && <button
            onClick={() => {
              handleAvatarDelete();
            }}
            className={styles.deleteAvatar}
            type="submit"
            disabled={isSavingProfile}
          >
            <span>Удалить аватар</span>
          </button>}

          <span className={styles.username}>@{username}</span>
          <Link to={`/user/${username}`} className={styles.myPostsLink}>
            Мои посты
          </Link>
          <div className={styles.avatarMessage}>
            {avatarError && (
              <p className={styles.avatarMessageError}>{avatarError}</p>
            )}
            {successAvatar && (
              <p className={styles.avatarMessageSuccess}>{successAvatar}</p>
            )}
          </div>
        </div>

        <section className={styles.formArea}>
          <form className={styles.form} onSubmit={handleSaveProfile}>
            <div className={styles.infoForm}>
              <label className={styles.field}>
                <span className={styles.label}>Имя:</span>
                <input
                  className={styles.input}
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                />
              </label>

              <label className={styles.field}>
                <span className={styles.label}>Фамилия:</span>
                <input
                  className={styles.input}
                  type="text"
                  value={surname}
                  onChange={(e) => setSurname(e.target.value)}
                />
              </label>

              <div className={styles.actions}>
                <div className={styles.messages}>
                  {changeInfoError && (
                    <p className={styles.error}>{changeInfoError}</p>
                  )}
                  {successChangeInfo && (
                    <p className={styles.success}>{successChangeInfo}</p>
                  )}
                </div>
                <button
                  className={styles.button}
                  type="submit"
                  disabled={isSavingProfile}
                >
                  <span className={styles.buttonSizer} aria-hidden="true">
                    Сохранение...
                  </span>
                  <span>{isSavingProfile ? "Сохранение..." : "Сохранить"}</span>
                </button>
              </div>
            </div>
          </form>

          <form className={styles.form} onSubmit={handleChangePassword}>
            <div className={styles.passwordForm}>
              <label className={styles.field}>
                <span className={styles.label}>Смена пароля:</span>
                <input
                  className={styles.input}
                  type="password"
                  placeholder="Старый пароль"
                  value={oldPassword}
                  onChange={(e) => setOldPassword(e.target.value)}
                />
              </label>

              <label className={styles.field}>
                <input
                  className={styles.input}
                  type="password"
                  placeholder="Новый пароль"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                />
              </label>

              <div className={styles.actions}>
                <div className={styles.messages}>
                  {changePasswordError && (
                    <p className={styles.error}>{changePasswordError}</p>
                  )}
                  {successChangePassword && (
                    <p className={styles.success}>{successChangePassword}</p>
                  )}
                </div>
                <button
                  className={styles.button}
                  type="submit"
                  disabled={isChangingPassword}
                >
                  <span className={styles.buttonSizer} aria-hidden="true">
                    Сохранение...
                  </span>
                  <span>{isChangingPassword ? "Сохранение..." : "Подтвердить"}</span>
                </button>
              </div>
            </div>
          </form>
        </section>
      </div>
    </main>
  );
};