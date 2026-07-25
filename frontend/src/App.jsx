import AppRouter from "./routes/AppRouter";

import { Toaster } from "react-hot-toast";

import ErrorBoundary from "./components/ErrorBoundary";

function App() {
  return (
    <ErrorBoundary>
      <AppRouter />

      <Toaster position="top-right" reverseOrder={false} />
    </ErrorBoundary>
  );
}

export default App;
