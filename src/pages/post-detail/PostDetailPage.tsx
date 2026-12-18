import { Link, useNavigate, useParams } from "react-router-dom";
import { useEffect, useState } from "react";
import { usePost } from "../../hooks/usePost";
import { useAuth } from "../../auth/AuthContext";
import { getCurrentUser, type CurrentUser } from "../../api/auth";
import { getRequestErrorMessage } from "../../api/errors";
import { deletePost } from "../../api/posts";
import { setTagBan } from "../../api/tags";
import styles from "./PostDetailPage.module.css";

const formatDate = (value: string): string =>
  new Intl.DateTimeFormat("ru-RU", {
    day: "numeric",
    month: "long",
    year: "numeric",
  }).format(new Date(value));

export const PostDetailPage = () => {
  const { id } = useParams();
  const postId = Number(id);
  const navigate = useNavigate();
  const { user } = useAuth();

  const { post, isLoading, error, retry } = usePost(postId);

  const [currentUser, setCurrentUser] = useState<CurrentUser | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);
  const [banningTagId, setBanningTagId] = useState<number | null>(null);

  useEffect(() => {
    if (!user) {
      setCurrentUser(null);
      return;
    }

    console.log(currentUser);

    let isCancelled = false;

    void getCurrentUser()
      .then((me) => {
        if (!isCancelled) setCurrentUser(me);
      })
      .catch(() => {
        if (!isCancelled) setCurrentUser(null);
      });

    return () => {
      isCancelled = true;
    };
  }, [user]);

  useEffect(() => {
    setActionError(null);
  }, [postId]);

  if (isLoading) {
    return (
      <div className={styles.post_page}>
        <div className={styles.content}>
          <p>Загрузка...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className={styles.post_page}>
        <div className={styles.content}>
          <p className={styles.error}>{error}</p>
          <button type="button" onClick={retry}>
            Повторить
          </button>
        </div>
      </div>
    );
  }

  if (!post) {
    return (
      <div className={styles.post_page}>
        <div className={styles.content}>
          <p>Пост не найден</p>
        </div>
      </div>
    );
  }

  const isAdmin = currentUser?.role === "admin";
  const canDeletePost = isAdmin || currentUser?.id === post.author.id;
  const visibleTags = post.tags ?? [];

  const handleDeletePost = async () => {
    if (!canDeletePost || isDeleting) return;
    if (!window.confirm(`Удалить пост «${post.name}»?`)) return;

    setIsDeleting(true);
    setActionError(null);

    try {
      await deletePost(post.id);
      navigate("/", { replace: true });
    } catch (err) {
      setActionError(getRequestErrorMessage(err));
    } finally {
      setIsDeleting(false);
    }
  };

  const handleBanTag = async (tagId: number, tagName: string) => {
    if (!isAdmin || banningTagId !== null) return;
    if (!window.confirm(`Забанить тег #${tagName}?`)) return;

    setBanningTagId(tagId);
    setActionError(null);

    try {
      await setTagBan(tagId, true);
    } catch (err) {
      setActionError(getRequestErrorMessage(err));
    } finally {
      setBanningTagId(null);
    }
  };

  return (
    <div className={styles.post_page}>
      <div className={styles.content_wrapper}>
        <Link to="/" className={styles.back_link}>
          <span aria-hidden="true">←</span> Назад к ленте
        </Link>

        <article className={styles.post}>
          <div className={styles.image_wrap}>
            <img src={post.image_url} alt={post.name} />
          </div>

          <div className={styles.info}>
            <div className={styles.author}>
              <img
                className={styles.author_avatar}
                aria-hidden="true"
                src={post.author.avatar_url}
              />
              <div className={styles.author_info}>
                <span className={styles.author_name}>
                  {post.author.username}
                </span>
                <span className={styles.date}>
                  {formatDate(post.created_at)}
                </span>
              </div>
            </div>

            <h1>{post.name}</h1>
            <p className={styles.description}>{post.description}</p>

            {visibleTags.length > 0 && (
              <div className={styles.tags}>
                {visibleTags.map((tag) => (
                  <span key={tag.id} className={styles.tag}>
                    #{tag.name}
                    {isAdmin && (
                      <button
                        type="button"
                        className={styles.ban_button}
                        title={`Забанить тег #${tag.name}`}
                        aria-label={`Забанить тег #${tag.name}`}
                        disabled={banningTagId !== null}
                        onClick={() => void handleBanTag(tag.id, tag.name)}
                      >
                        ×
                      </button>
                    )}
                  </span>
                ))}
              </div>
            )}

            {actionError && <p className={styles.error}>{actionError}</p>}

            {canDeletePost && (
              <div className={styles.actions}>
                <button
                  type="button"
                  className={styles.delete_button}
                  disabled={isDeleting}
                  onClick={() => void handleDeletePost()}
                >
                  {isDeleting ? "Удаление..." : "Удалить пост"}
                </button>
              </div>
            )}
          </div>
        </article>
      </div>
    </div>
  );
};
