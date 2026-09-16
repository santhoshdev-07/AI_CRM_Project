import {
    BrowserRouter,
    Routes,
    Route,
    Navigate,
} from "react-router-dom";

import KanbanPage from "./pages/KanbanPage";

import "./App.css";


function App() {

    return (

        <BrowserRouter>

            <Routes>

                {/* Home → Kanban */}

                <Route
                    path="/"
                    element={
                        <Navigate
                            to="/kanban"
                            replace
                        />
                    }
                />


                {/* Kanban */}

                <Route
                    path="/kanban"
                    element={<KanbanPage />}
                />

            </Routes>

        </BrowserRouter>
    );
}


export default App;