import {useLayoutEffect, useRef} from "react";
import {BrowserRouter, Routes, Route, useLocation} from "react-router-dom";
import LoginPage from "./pages/login/LoginPage";
import RegisterPage from "./pages/register/RegisterPage";
import NotFoundPage from "./pages/not-found/NotFoundPage";
import "./App.css";
import {Header} from "./components/layout/header/Header";
import {HomePage} from "./pages/home/HomePage";
import CreatePostPage from "./pages/create-post/CreatePostPage";
import {PostDetailPage} from "./pages/post-detail/PostDetailPage";
import {AuthProvider} from "./auth/AuthContext";
import {Footer} from "./components/layout/footer/Footer";
import AboutUsPage from "./pages/about-us/AboutUsPage";
import {AccountPage} from "./pages/account/AccountPage.tsx";
import {UserPostsPage} from "./pages/user-posts/UserPostsPage";
import {getScrollPosition} from "./utils/scrollMemory";

function ScrollManager() {
  const location = useLocation();
  const prevPathnameRef = useRef<string | null>(null);

  useLayoutEffect(() => {
    const prevPathname = prevPathnameRef.current;
    prevPathnameRef.current = location.pathname;

    if (prevPathname === location.pathname) {
      return;
    }

    const savedPosition =
      location.pathname === "/" ? getScrollPosition(location.key) : undefined;

    window.scrollTo({
      top: savedPosition ?? 0,
      left: 0,
      behavior: "instant",
    });
  }, [location.pathname, location.key]);

  return null;
}

function App() {
  return (
    <BrowserRouter>
      <ScrollManager/>
      <AuthProvider>
        <main>
          <Header/>
          <Routes>
            <Route path="/" element={<HomePage/>}/>
            <Route path="/account" element={<AccountPage/>}/>
            <Route path="/login" element={<LoginPage/>}/>
            <Route path="/register" element={<RegisterPage/>}/>
            <Route path="/about_us" element={<AboutUsPage/>}/>
            <Route path="/create_post" element={<CreatePostPage/>}/>
            <Route path="/post/:id" element={<PostDetailPage/>}/>
            <Route path="/user/:username" element={<UserPostsPage/>}/>
            <Route path="*" element={<NotFoundPage/>}/>
          </Routes>
          <Footer/>
        </main>

      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
