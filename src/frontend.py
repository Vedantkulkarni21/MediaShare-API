import streamlit as st

st.title("Simple Social")
st.write("App is running!")
import requests
import base64
import urllib.parse

st.set_page_config(page_title="Simple Social", layout="wide")

API_URL = "http://localhost:8000"

# Initialize session state
if "token" not in st.session_state:
    st.session_state.token = None

if "user" not in st.session_state:
    st.session_state.user = None


def get_headers():
    if st.session_state.token:
        return {
            "Authorization": f"Bearer {st.session_state.token}"
        }
    return {}


def login_page():
    st.title("🚀 Welcome to Simple Social")

    username = st.text_input("Username:")
    email = st.text_input("Email:")
    password = st.text_input("Password:", type="password")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Login",
            type="primary",
            use_container_width=True
        ):
            if not email or not password:
                st.warning("Enter email and password")
                return

            login_data = {
                "username": email,
                "password": password
            }

            response = requests.post(
                f"{API_URL}/auth/jwt/login",
                data=login_data
            )

            if response.status_code == 200:
                token_data = response.json()

                st.session_state.token = token_data["access_token"]

                user_response = requests.get(
                    f"{API_URL}/users/me",
                    headers=get_headers()
                )

                if user_response.status_code == 200:
                    st.session_state.user = user_response.json()
                    st.rerun()
                else:
                    st.error("Failed to get user info")

            else:
                st.error("Invalid email or password!")

    with col2:
        if st.button(
            "Sign Up",
            type="secondary",
            use_container_width=True
        ):
            if not username or not email or not password:
                st.warning("Enter username, email and password")
                return

            signup_data = {
                "username": username,
                "email": email,
                "password": password
            }

            response = requests.post(
                f"{API_URL}/auth/register",
                json=signup_data
            )

            if response.status_code == 201:
                st.success(
                    "Account created successfully! You can now login."
                )
            else:
                error_detail = response.json().get(
                    "detail",
                    "Registration failed"
                )

                st.error(
                    f"Registration failed: {error_detail}"
                )


def upload_page():
    st.title("📸 Share Something")

    uploaded_file = st.file_uploader(
        "Choose media",
        type=[
            "png",
            "jpg",
            "jpeg",
            "mp4",
            "avi",
            "mov",
            "mkv",
            "webm"
        ]
    )

    caption = st.text_area(
        "Caption:",
        placeholder="What's on your mind?"
    )

    if uploaded_file and st.button(
        "Share",
        type="primary"
    ):

        with st.spinner("Uploading..."):

            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file.getvalue(),
                    uploaded_file.type
                )
            }

            data = {
                "caption": caption
            }

            response = requests.post(
                f"{API_URL}/upload",
                files=files,
                data=data,
                headers=get_headers()
            )

            if response.status_code == 200:
                st.success("Posted!")
                st.rerun()
            else:
                st.error(
                    f"Upload failed: {response.text}"
                )


def encode_text_for_overlay(text):

    if not text:
        return ""

    base64_text = base64.b64encode(
        text.encode("utf-8")
    ).decode("utf-8")

    return urllib.parse.quote(base64_text)


def create_transformed_url(
    original_url,
    transformation_params,
    caption=None
):

    if caption:

        encoded_caption = encode_text_for_overlay(
            caption
        )

        text_overlay = (
            f"l-text,"
            f"ie-{encoded_caption},"
            f"ly-N20,"
            f"lx-20,"
            f"fs-100,"
            f"co-white,"
            f"bg-000000A0,"
            f"l-end"
        )

        transformation_params = text_overlay

    if not transformation_params:
        return original_url

    parts = original_url.split("/")

    base_url = "/".join(parts[:4])
    file_path = "/".join(parts[4:])

    return (
        f"{base_url}/tr:{transformation_params}/{file_path}"
    )


def feed_page():

    st.title("🏠 Feed")

    response = requests.get(
        f"{API_URL}/feed",
        headers=get_headers()
    )

    if response.status_code != 200:
        st.error("Failed to load feed")
        return

    posts = response.json()["posts"]

    if not posts:
        st.info(
            "No posts yet! Be the first to share something."
        )
        return

    for post in posts:

        st.markdown("---")

        # Header
        col1, col2 = st.columns([4, 1])

        with col1:

            st.markdown(
                f"**@{post['username']}** • "
                f"{post['created_at'][:10]}"
            )

        with col2:

            if post.get("is_owner", False):

                if st.button(
                    "🗑️",
                    key=f"delete_{post['id']}",
                    help="Delete post"
                ):

                    response = requests.delete(
                        f"{API_URL}/delete/{post['id']}",
                        headers=get_headers()
                    )

                    if response.status_code == 200:
                        st.success("Post deleted!")
                        st.rerun()

                    else:
                        st.error(
                            f"Failed to delete post: "
                            f"{response.text}"
                        )

        # Caption
        caption = post.get(
            "caption",
            ""
        )

        # Media
        if post["file_type"] == "image":

            image_url = create_transformed_url(
                post["url"],
                "",
                caption
            )

            st.image(
                image_url,
                width=400
            )

        else:

            video_url = create_transformed_url(
                post["url"],
                "w-400,h-200,cm-pad_resize,bg-blurred"
            )

            st.video(
                video_url,
                width=400
            )

            if caption:
                st.caption(caption)

        st.markdown("")


# Main app
if st.session_state.user is None:

    login_page()

else:

    st.sidebar.title(
        f"👋 Hi @{st.session_state.user['username']}!"
    )

    if st.sidebar.button("Logout"):

        st.session_state.user = None
        st.session_state.token = None

        st.rerun()

    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Navigate:",
        [
            "🏠 Feed",
            "📸 Upload"
        ]
    )

    if page == "🏠 Feed":
        feed_page()

    else:
        upload_page()