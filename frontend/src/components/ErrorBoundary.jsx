import { Component } from "react";

/**
 * Last line of defence for a render-time crash.
 *
 * Without this, one thrown error inside any page unmounts the entire React
 * tree and leaves the user staring at a blank black screen with no way back.
 */
class ErrorBoundary extends Component {
  state = { hasError: false };

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error, info) {
    // Kept as console.error deliberately: there is no error-reporting service
    // wired up yet, and swallowing this silently would make a white-screen bug
    // impossible to diagnose from a user's browser console.
    console.error("Unhandled render error:", error, info?.componentStack);
  }

  handleReset = () => {
    this.setState({ hasError: false });

    window.location.assign("/");
  };

  render() {
    if (!this.state.hasError) {
      return this.props.children;
    }

    return (
      <div
        role="alert"
        className="flex min-h-screen flex-col items-center justify-center bg-[#020817] px-6 text-center text-white"
      >
        <div className="mb-6 text-7xl" aria-hidden="true">
          🎬
        </div>

        <h1 className="text-4xl font-black">Something broke on our end</h1>

        <p className="mt-4 max-w-md text-lg leading-8 text-slate-400">
          The page could not be displayed. Going back to the homepage usually
          clears it up.
        </p>

        <button
          onClick={this.handleReset}
          className="mt-8 rounded-2xl bg-red-500 px-8 py-4 font-bold text-white transition hover:bg-red-600 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-400"
        >
          Back to home
        </button>
      </div>
    );
  }
}

export default ErrorBoundary;
