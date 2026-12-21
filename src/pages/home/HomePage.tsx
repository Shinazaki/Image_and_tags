import styles from "./HomePage.module.css";
import {useLocation, useNavigate, useSearchParams} from "react-router-dom";
import {useAuth} from "../../auth/AuthContext";
import {PostCard} from "../../components/common/post-card/PostCard";
import {usePostsFeed} from "../../hooks/usePostsFeed";
import {rememberFeedHistoryEntry} from "../../hooks/useBackToFeed";
import {saveScrollPosition} from "../../utils/scrollMemory";
import type {PostsSort} from "../../api/posts";
import {useEffect, useRef, type ChangeEvent} from "react";

const SKELETON_COUNT = 9;

const SORT_VALUES: PostsSort[] = ["new", "old", "likes"];

const isPostsSort = (value: string | null): value is PostsSort =>
  value !== null && (SORT_VALUES as string[]).includes(value);

export const HomePage = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [searchParams, setSearchParams] = useSearchParams();
  const {user} = useAuth();
  const mascotRef = useRef<HTMLImageElement>(null);

  const query = (searchParams.get("q") ?? "").trim().slice(0, 128);
  const sortParam = searchParams.get("sort");
  const sort: PostsSort = isPostsSort(sortParam) ? sortParam : "new";

  const {posts, isLoading, error, hasMore, loadMore, retry} =
    usePostsFeed({query, sort});

  const handleSortChange = (event: ChangeEvent<HTMLSelectElement>) => {
    const value = event.target.value;
    const nextSort: PostsSort = isPostsSort(value) ? value : "new";
    const nextParams = new URLSearchParams(searchParams);

    if (nextSort === "new") {
      nextParams.delete("sort");
    } else {
      nextParams.set("sort", nextSort);
    }

    setSearchParams(nextParams);
  };

  useEffect(() => {
    rememberFeedHistoryEntry();
  }, [location.key]);

  useEffect(() => {
    const save = () => saveScrollPosition(location.key, window.scrollY);

    save();
    window.addEventListener("scroll", save, {passive: true});

    return () => {
      window.removeEventListener("scroll", save);
    };
  }, [location.key]);

  useEffect(() => {
    const mascot = mascotRef.current;
    const footer = document.querySelector("footer");

    if (!mascot || !footer) {
      return;
    }

    let frame = 0;

    const update = () => {
      const rect = footer.getBoundingClientRect();
      const shift = Math.max(0, window.innerHeight - rect.top);

      mascot.style.transform = `translate3d(0, -${shift}px, 0)`;
    };

    const scheduleUpdate = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(update);
    };

    scheduleUpdate();
    window.addEventListener("scroll", scheduleUpdate, {passive: true});
    window.addEventListener("resize", scheduleUpdate);

    const observer = new ResizeObserver(scheduleUpdate);
    observer.observe(document.body);

    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", scheduleUpdate);
      window.removeEventListener("resize", scheduleUpdate);
      observer.disconnect();
    };
  }, []);

  const isInitialLoading = isLoading && posts.length === 0;
  const isEmpty = !isLoading && !error && posts.length === 0;
  const showLoadMore = hasMore && !error && posts.length > 0;

  return (
    <div className={styles.home_page}>
      <img
        ref={mascotRef}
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
          <label className={styles.sort_control}>
            <span>Сортировка:</span>
            <select value={sort} onChange={handleSortChange}>
              <option value="new">Сначала новые</option>
              <option value="old">Сначала старые</option>
              <option value="likes">По лайкам</option>
            </select>
          </label>
        </div>

        <div className={styles.posts_grid}>
          {isInitialLoading
            ? Array.from({length: SKELETON_COUNT}, (_, index) => (
              <div key={index} className={styles.skeleton_card}/>
            ))
            : posts.map((post) => <PostCard key={post.id} post={post}/>)}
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