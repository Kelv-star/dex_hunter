from app_factory import build_app
from lock import acquire_instance_lock, release_instance_lock


def main() -> None:
    acquire_instance_lock()
    try:
        app = build_app()
        app.run_polling(drop_pending_updates=False, poll_interval=3, bootstrap_retries=-1)
    finally:
        release_instance_lock()


if __name__ == "__main__":
    main()
