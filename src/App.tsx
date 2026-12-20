import {BrowserRouter, Routes, Route} from "react-router-dom";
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
import {AccountPage} from "./pages/account-page/AccountPage.tsx";

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Header/>
        <main>
          <Routes>
            <Route path="/" element={<HomePage/>}/>
            <Route path="/account" element={<AccountPage/>}/>
            <Route path="/login" element={<LoginPage/>}/>
            <Route path="/register" element={<RegisterPage/>}/>
            <Route path="/about_us" element={<AboutUsPage/>}/>
            <Route path="/create_post" element={<CreatePostPage/>}/>
            <Route path="/post/:id" element={<PostDetailPage/>}/>
            <Route path="*" element={<NotFoundPage/>}/>
          </Routes>
        </main>
        <Footer/>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
