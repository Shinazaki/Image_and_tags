import { useState } from "react";
import styles from "./HomePage.module.css";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../../auth/AuthContext";

const MOCK_POSTS = Array.from({ length: 9 }, (_, i) => ({
  id: i,
  imageUrl: "",
  name: "test",
}));

export const HomePage = () => {
  const [sortOrder, setSortOrder] = useState<"newest" | "oldest">("newest");
  const navigate = useNavigate();
  const toggleSort = () => {
    setSortOrder((prev) => (prev === "newest" ? "oldest" : "newest"));
  };
  const { user } = useAuth();
  return (
    <div className={styles.home_page}>
      <img
        src="/images/rook_left.png"
        alt="Грач"
        className={styles.mascot_left}
      />

      <div className={styles.content_wrapper}>
        <div className={styles.controls_bar}>
          <button
            type="button"
            className={styles.sort_button}
            onClick={toggleSort}
          >
            <span>
              Сортировка:{" "}
              {sortOrder === "newest" ? "Сначала новые" : "Сначала старые"}
            </span>
            <span className={styles.sort_icon}>⇅</span>
          </button>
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
          {MOCK_POSTS.map((post) => (
            <article key={post.id} className={styles.post_card}>
              <div className={styles.image_placeholder}>
                {post.imageUrl && (
                  <img src={post.imageUrl} alt={`Пост ${post.id}`} />
                )}
              </div>
              <p>от {post.name}</p>
            </article>
          ))}
        </div>
      </div>
    </div>
  );
};
