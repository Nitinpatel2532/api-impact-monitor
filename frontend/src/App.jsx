import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { GuestRoute, ProtectedRoute } from './components/RouteGuards'
import { AuthProvider } from './context/AuthContext'
import Changes from './pages/Changes'
import Dashboard from './pages/Dashboard'
import EndpointDetail from './pages/EndpointDetail'
import { EditEndpoint, NewEndpoint } from './pages/EndpointFormPages'
import Endpoints from './pages/Endpoints'
import Incidents from './pages/Incidents'
import Login from './pages/Login'
import NotFound from './pages/NotFound'
import Register from './pages/Register'

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<GuestRoute />}>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
          </Route>
          <Route element={<ProtectedRoute />}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/endpoints" element={<Endpoints />} />
            <Route path="/endpoints/new" element={<NewEndpoint />} />
            <Route path="/endpoints/:id" element={<EndpointDetail />} />
            <Route path="/endpoints/:id/edit" element={<EditEndpoint />} />
            <Route path="/changes" element={<Changes />} />
            <Route path="/incidents" element={<Incidents />} />
          </Route>
          <Route path="*" element={<NotFound />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
