"""Run locally: python app.py (or double-click BASLAT.cmd on Windows)."""
import argparse
import threading
import webbrowser

from narrator.web import create_app


def main():
    parser = argparse.ArgumentParser(description='Trocki Ses Stüdyosu')
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=7860)
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    app = create_app()
    if not args.no_browser:
        threading.Timer(1.5, lambda: webbrowser.open(f'http://127.0.0.1:{args.port}')).start()
    print('\nTrocki Ses Stüdyosu — Kapatmak için bu pencerede Ctrl+C\n')
    app.run(host=args.host, port=args.port, debug=False, threaded=True, use_reloader=False)


if __name__ == '__main__':
    main()
