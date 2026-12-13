import styles from "./HomePage.module.css";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../../auth/AuthContext";
import { PostCard } from "../../components/common/post-card/PostCard";
import { usePostsFeed } from "../../hooks/usePostsFeed";

const SKELETON_COUNT = 9;

export const HomePage = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const { posts, isLoading, error, hasMore, loadMore, retry } = usePostsFeed();

  const isInitialLoading = isLoading && posts.length === 0;
  const isEmpty = !isLoading && !error && posts.length === 0;
  const showLoadMore = hasMore && !error && posts.length > 0;

  return (
    <div className={styles.home_page}>
      <img
        src="/images/rook_left.png"
        alt="Грач"
        className={styles.mascot_left}
      />

      <div className={styles.content_wrapper}>
        <div className={styles.controls_bar}>
          {user ? (
            <button
              type="button"
              className={styles.post_button}
              onClick={() => navigate("/create_post")}
            >
              <span>Добавить пост</span>
            </button>
          ) : null}
        </div>

        <div className={styles.posts_grid}>
          {isInitialLoading
            ? Array.from({ length: SKELETON_COUNT }, (_, index) => (
                <div key={index} className={styles.skeleton_card} />
              ))
            : posts.map((post) => <PostCard key={post.id} post={post} />)}
        </div>

        {showLoadMore && (
          <div className={styles.load_more_wrap}>
            <button
              type="button"
              className={styles.load_more_button}
              onClick={loadMore}
              disabled={isLoading}
            >
              {isLoading ? "Загрузка..." : "Показать ещё"}
            </button>
          </div>
        )}

        {error && (
          <div className={styles.state_block}>
            <p>{error}</p>
            <button
              type="button"
              className={styles.retry_button}
              onClick={retry}
              disabled={isLoading}
            >
              Повторить
            </button>
          </div>
        )}

        {isEmpty && <p className={styles.state_block}>Пока нет постов</p>}

        {!hasMore && posts.length > 0 && (
          <p className={styles.end_message}>Постов больше нет</p>
        )}
      </div>
    </div>
  );
};
