import React, { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Menu, X, Atom, LogOut, User } from 'lucide-react';
import { authService } from '../services/api';

const Navbar = () => {
  const navigate = useNavigate();
  const [isScrolled, setIsScrolled] = useState(false);
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const currentUser = authService.getCurrentUser();

  const handleLogout = () => {
    authService.logoutUser();
    setIsMobileMenuOpen(false);
    navigate('/login');
  };

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 20);
    };
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <nav
      className={`fixed w-full z-50 transition-all duration-300 ${
        isScrolled
          ? 'bg-[#0b1121]/80 backdrop-blur-md border-b border-white/10 shadow-[0_4px_30px_rgba(0,0,0,0.1)]'
          : 'bg-transparent'
      }`}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-20">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-2 cursor-pointer group">
            <div className="p-2 bg-blue-500/10 rounded-lg group-hover:bg-blue-500/20 transition-colors duration-300">
              <Atom className="w-8 h-8 text-blue-400 group-hover:text-blue-300 transition-colors" />
            </div>
            <span className="text-xl font-bold bg-gradient-to-r from-blue-400 to-emerald-400 bg-clip-text text-transparent">
              MaterialAI
            </span>
          </Link>

          {/* Desktop Navigation */}
          <div className="hidden md:block">
            <div className="ml-10 flex items-center space-x-8">
              <Link to="/#home" className="text-gray-300 hover:text-white transition-colors duration-200 text-sm font-medium">Home</Link>
              <Link to="/about" className="text-gray-300 hover:text-white transition-colors duration-200 text-sm font-medium">About</Link>
              
              {currentUser ? (
                <>
                  <Link to="/dashboard" className="text-gray-300 hover:text-white transition-colors duration-200 text-sm font-medium">Discover Materials</Link>
                  <div className="flex items-center gap-4 ml-4 pl-4 border-l border-white/10">
                    <span className="text-sm font-medium text-emerald-400 flex items-center gap-2">
                       <User className="w-4 h-4"/> {currentUser.name}
                    </span>
                    <button onClick={handleLogout} className="text-gray-400 hover:text-red-400 transition-colors" title="Logout">
                      <LogOut className="w-5 h-5" />
                    </button>
                    <Link to="/dashboard" className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 text-white text-sm font-medium rounded-lg transition-all duration-300 shadow-[0_0_15px_rgba(59,130,246,0.5)] hover:shadow-[0_0_25px_rgba(59,130,246,0.6)]">
                      Launch App
                    </Link>
                  </div>
                </>
              ) : (
                <>
                  <div className="flex items-center gap-4 ml-4 pl-4 border-l border-white/10">
                    <Link to="/login" className="text-gray-300 hover:text-white transition-colors duration-200 text-sm font-medium">Log in</Link>
                    <Link to="/register" className="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-medium rounded-lg transition-all duration-300 shadow-[0_0_15px_rgba(52,211,153,0.3)] hover:shadow-[0_0_25px_rgba(52,211,153,0.5)]">
                      Sign Up
                    </Link>
                  </div>
                </>
              )}
            </div>
          </div>

          {/* Mobile menu button */}
          <div className="md:hidden flex items-center">
            <button
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              className="p-2 rounded-md text-gray-400 hover:text-white hover:bg-white/5 transition-colors focus:outline-none"
            >
              {isMobileMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu */}
      <div className={`md:hidden absolute w-full transition-all duration-300 ease-in-out ${
          isMobileMenuOpen ? 'opacity-100 translate-y-0 visible' : 'opacity-0 -translate-y-4 invisible'
        }`}
      >
        <div className="px-4 pt-2 pb-6 space-y-1 bg-[#0b1121]/95 backdrop-blur-xl border-b border-white/10 shadow-2xl">
          <Link to="/#home" onClick={() => setIsMobileMenuOpen(false)} className="block px-3 py-3 text-base font-medium text-gray-300 hover:text-white hover:bg-white/5 rounded-md transition-colors">Home</Link>
          <Link to="/about" onClick={() => setIsMobileMenuOpen(false)} className="block px-3 py-3 text-base font-medium text-gray-300 hover:text-white hover:bg-white/5 rounded-md transition-colors">About</Link>
          
          {currentUser ? (
            <>
              <Link to="/dashboard" onClick={() => setIsMobileMenuOpen(false)} className="block px-3 py-3 text-base font-medium text-gray-300 hover:text-white hover:bg-white/5 rounded-md transition-colors">Discover Materials</Link>
              <div className="px-3 py-3 border-t border-white/10 mt-2 flex justify-between items-center text-emerald-400">
                <span className="flex items-center gap-2"><User className="w-4 h-4"/> {currentUser.name}</span>
                <button onClick={handleLogout} className="text-gray-400 hover:text-red-400 w-auto text-sm p-2 bg-white/5 rounded-md">Logout</button>
              </div>
              <Link to="/dashboard" onClick={() => setIsMobileMenuOpen(false)} className="block text-center w-full mt-2 px-5 py-3 bg-blue-600 hover:bg-blue-500 text-white font-medium rounded-lg transition-colors">
                Launch App
              </Link>
            </>
          ) : (
            <>
              <div className="border-t border-white/10 mt-2 pt-2">
                <Link to="/login" onClick={() => setIsMobileMenuOpen(false)} className="block px-3 py-3 text-base font-medium text-gray-300 hover:text-white hover:bg-white/5 rounded-md transition-colors">Login</Link>
                <Link to="/register" onClick={() => setIsMobileMenuOpen(false)} className="block text-center w-full mt-2 px-5 py-3 bg-emerald-600 hover:bg-emerald-500 text-white font-medium rounded-lg transition-colors">
                  Create Account
                </Link>
              </div>
            </>
          )}
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
