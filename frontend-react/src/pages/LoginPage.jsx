import React, { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useApp } from '../context/AppContext';
import { apiClient } from '../api/client';
import { AppShell } from '../components/AppShell';
import { Tabs } from '../components/Tabs';
import { TextField } from '../components/TextField';
import { Alert } from '../components/Alert';

export function LoginPage() {
  const { loginSession, showToast } = useApp();
  const navigate = useNavigate();
  const location = useLocation();
  const redirectTarget = location.state?.from || '/finder';

  const [tab, setTab] = useState('login'); // 'login' | 'register' | 'verify'
  const [loginType, setLoginType] = useState('user');
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [cityDistrict, setCityDistrict] = useState('');
  const [stateName, setStateName] = useState('');
  const [otpCode, setOtpCode] = useState('');
  const [devOtpHint, setDevOtpHint] = useState('');
  const [infoMsg, setInfoMsg] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  const handleLogin = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setErrorMsg('');
    setInfoMsg('');
    try {
      const res = await apiClient.login(email.trim(), password);
      if (loginType === 'user' && res.user?.role === 'admin') {
        setErrorMsg('This account is an organization admin. Select Admin sign in.');
        return;
      }
      loginSession(res.access_token, res.user);
      showToast('Signed in');
      navigate(loginType === 'admin' || res.user?.role === 'admin' ? '/admin' : redirectTarget, { replace: true });
    } catch (err) {
      if (err.message && err.message.includes('EMAIL_NOT_VERIFIED')) {
        setErrorMsg('Your email is not verified yet. Enter the 6-digit verification code sent to your inbox or click Resend Code.');
        setTab('verify');
      } else {
        setErrorMsg(err.message);
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setErrorMsg('');
    setInfoMsg('');
    try {
      const res = await apiClient.register({
        full_name: fullName.trim(),
        email: email.trim(),
        password,
        city_district: cityDistrict.trim() || null,
        state: stateName.trim() || null,
      });
      setInfoMsg(res.message || 'Verification code sent to your email.');
      setDevOtpHint(res.dev_otp || '');
      setTab('verify');
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleVerifyOtp = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setErrorMsg('');
    try {
      const res = await apiClient.verifyEmail(email.trim(), otpCode.trim());
      loginSession(res.access_token, res.user);
      showToast('Email verified — welcome to Sahaya');
      navigate(redirectTarget, { replace: true });
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleResendOtp = async () => {
    setSubmitting(true);
    setErrorMsg('');
    try {
      const res = await apiClient.resendOtp(email.trim());
      setInfoMsg(res.message || 'A new 6-digit verification code has been sent.');
      setDevOtpHint(res.dev_otp || '');
    } catch (err) {
      setErrorMsg(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AppShell>
      <div className="step-fade" style={{ maxWidth: 480, margin: '0 auto' }}>
        <div className="paper-card">
          <h1 className="type-page-title" style={{ marginBottom: 'var(--s-2)' }}>
            {tab === 'verify'
              ? 'Verify your email'
              : tab === 'login'
              ? 'Sign in to Sahaya'
              : 'Create your account'}
          </h1>
          <p className="type-helper" style={{ marginBottom: 'var(--s-4)' }}>
            {tab === 'verify'
              ? `We sent a 6-digit confirmation code to ${email}. Enter it below to unlock the Guided Support Finder and Verified Directory.`
              : 'Create a verified account or sign in before entering the Guided Support Finder and Verified Directory. In an immediate emergency, call 112 anytime.'}
          </p>

          {tab !== 'verify' && (
            <div style={{ marginBottom: 'var(--s-3)' }}>
              <Tabs
                activeId={loginType}
                onChange={(next) => {
                  setLoginType(next);
                  setErrorMsg('');
                  setInfoMsg('');
                  if (next === 'admin') {
                    navigate('/admin/login');
                  }
                }}
                items={[
                  { id: 'user', label: 'Login as User' },
                  { id: 'admin', label: 'Login as Admin' },
                ]}
              />
            </div>
          )}

          {tab !== 'verify' && (
            <Tabs
              activeId={tab}
              onChange={(next) => {
                setTab(next);
                setErrorMsg('');
                setInfoMsg('');
              }}
              items={[
                { id: 'login', label: 'Sign in' },
                { id: 'register', label: 'Create account' },
              ]}
            />
          )}

          {infoMsg && <Alert variant="info">{infoMsg}</Alert>}
          {devOtpHint && (
            <Alert variant="warning">
              Local Dev Mode (SMTP not configured): Your verification code is <strong>{devOtpHint}</strong>
            </Alert>
          )}
          {errorMsg && <Alert variant="error">{errorMsg}</Alert>}

          {tab === 'verify' ? (
            <form onSubmit={handleVerifyOtp}>
              <TextField
                id="verify-email"
                label="Email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
              <TextField
                id="verify-otp"
                label="6-Digit Verification Code"
                required
                maxLength={6}
                placeholder="123456"
                value={otpCode}
                onChange={(e) => setOtpCode(e.target.value)}
              />
              <button
                type="submit"
                className="btn-primary"
                style={{ width: '100%', marginTop: 'var(--s-2)' }}
                disabled={submitting}
              >
                {submitting ? 'Verifying...' : 'Verify & Continue'}
              </button>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 'var(--s-3)' }}>
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={handleResendOtp}
                  disabled={submitting}
                >
                  Resend code
                </button>
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => {
                    setTab('login');
                    setErrorMsg('');
                  }}
                >
                  Back to sign in
                </button>
              </div>
            </form>
          ) : tab === 'login' ? (
            <form onSubmit={handleLogin}>
              <TextField
                id="login-email"
                label="Email"
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
              <TextField
                id="login-password"
                label="Password"
                type="password"
                required
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
              <button
                type="submit"
                className="btn-primary"
                style={{ width: '100%', marginTop: 'var(--s-2)' }}
                disabled={submitting}
              >
                {submitting ? 'Signing in...' : 'Sign in'}
              </button>
            </form>
          ) : (
            <form onSubmit={handleRegister}>
              <TextField
                id="reg-name"
                label="Full name"
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
              />
              <TextField
                id="reg-email"
                label="Email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
              <TextField
                id="reg-password"
                label="Password (at least 8 characters)"
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
              <TextField
                id="reg-state"
                label="State (optional)"
                value={stateName}
                onChange={(e) => setStateName(e.target.value)}
              />
              <TextField
                id="reg-city"
                label="City or district (optional)"
                value={cityDistrict}
                onChange={(e) => setCityDistrict(e.target.value)}
              />
              <button
                type="submit"
                className="btn-primary"
                style={{ width: '100%', marginTop: 'var(--s-2)' }}
                disabled={submitting}
              >
                {submitting ? 'Creating account...' : 'Create account & send verification code'}
              </button>
            </form>
          )}
        </div>
      </div>
    </AppShell>
  );
}
