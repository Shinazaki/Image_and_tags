import { Link, useParams } from "react-router-dom";
import { PostCard } from "../../components/common/post-card/PostCard";
import { usePost } from "../../hooks/usePost";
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

  const { post, isLoading, error, retry } = usePost(postId);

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

  return (
    <div className={styles.post_page}>
      <div className={styles.content}>
        <Link to="/" className={styles.back_link}>
          <span aria-hidden="true">←</span> Назад к ленте
        </Link>

        <article className={styles.post}>
          <div className={styles.image_wrap}>
            <img src={post.image_url} alt={post.name} />
          </div>

          <div className={styles.info}>
            <div className={styles.author}>
              <span className={styles.author_avatar} aria-hidden="true">
                {post.author.username.charAt(0).toUpperCase()}
              </span>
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

            <div className={styles.tags}>
              {post.tags.map((tag) => (
                <span key={tag.id} className={styles.tag}>
                  #{tag.name}
                  <button
                    type="button"
                    className={styles.ban_button}
                    title={`Забанить тег #${tag.name}`}
                    aria-label={`Забанить тег #${tag.name}`}
                  >
                    ×
                  </button>
                </span>
              ))}
            </div>

            <div className={styles.actions}>
              <button type="button" className={styles.delete_button}>
                Удалить пост
              </button>
            </div>
          </div>
        </article>
      </div>
    </div>
  );
};
