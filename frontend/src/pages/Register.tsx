import { h } from 'preact';
import { useState, useEffect, useCallback } from 'preact/hooks';
import { useNavigate, Link } from 'react-router-dom';
import api from '../api';
import { saveAuth } from '../auth';

type Role = 'student' | 'teacher' | 'headteacher';

interface FormData {
  firstName: string;
  lastName: string;
  email: string;
  password: string;
  confirmPassword: string;
  role: Role;
  department?: string;
}

interface ShowRoleFields {
  teacher: boolean;
  headteacher: boolean;
}

interface RoleOption {
  value: Role;
  label: string;
  description: string;
}

const ROLE_DESCRIPTIONS: { [key in Role]: string } = {
  student: "Access learning materials, submit assignments, and track progress",
  teacher: "Create and manage classes, grade assignments, and track student progress",
  headteacher: "Manage teachers and students, view school-wide reports, and oversee classes"
};

const ROLE_OPTIONS = [
  {
    value: "student",
    label: "Student",
    description: ROLE_DESCRIPTIONS.student
  },
  {
    value: "teacher",
    label: "Teacher",
    description: ROLE_DESCRIPTIONS.teacher
  },
  {
    value: "headteacher",
    label: "Head Teacher",
    description: ROLE_DESCRIPTIONS.headteacher
  }
];

const Register = () => {
  const [formData, setFormData] = useState<FormData>({
    firstName: '',
    lastName: '',
    email: '',
    password: '',
    confirmPassword: '',
    role: 'student',
    department: '',
  });
  
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [passwordStrength, setPasswordStrength] = useState(0);
  const [showRoleFields, setShowRoleFields] = useState<ShowRoleFields>({
    teacher: false,
    headteacher: false,
  });
  
  const navigate = useNavigate();

  const handleChange = useCallback((e: h.JSX.TargetedEvent<HTMLInputElement | HTMLSelectElement>): void => {
    const target = e.target as HTMLInputElement | HTMLSelectElement;
    const { name, value } = target;
    
    setFormData((prev: FormData) => ({
      ...prev,
      [name]: value,
    }));

    if (name === 'password') {
      let strength = 0;
      if (value.length >= 8) strength++;
      if (value.length >= 12) strength++;
      if (/[A-Z]/.test(value)) strength++;
      if (/[0-9]/.test(value)) strength++;
      if (/[^A-Za-z0-9]/.test(value)) strength++;
      setPasswordStrength(Math.min(strength, 4));
    }
  }, []);

  const handleSubmit = useCallback(async (e: h.JSX.TargetedEvent<HTMLFormElement>): Promise<void> => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match');
      setLoading(false);
      return;
    }

    const registrationData = {
      username: `${formData.firstName.toLowerCase()}.${formData.lastName.toLowerCase()}`,
      email: formData.email,
      password: formData.password,
      role: formData.role,
      first_name: formData.firstName,
      last_name: formData.lastName,
      ...(formData.role === 'teacher' && formData.department && { department: formData.department }),
    };

    try {
      const res = await api.post('/auth/register', registrationData);
      const { data } = res;
      saveAuth(data.access_token, data.user);
      navigate('/');
    } catch (err: unknown) {
      const error = err as { response?: { data?: { message?: string } }; message?: string };
      setError(
        error?.response?.data?.message ||
        error?.message ||
        'Registration failed. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  }, [formData, navigate]);

  return (
    <div class="register-form-container">
      <h1 class="register-form-title">Create Your Account</h1>
      
      {error && <div class="error-message" style={{ color: 'red', marginBottom: '1rem' }}>{error}</div>}
      
      <form onSubmit={handleSubmit}>
        <div class="form-row">
          <div class="form-group">
            <label htmlFor="firstName">First Name</label>
            <input
              id="firstName"
              name="firstName"
              value={formData.firstName}
              onChange={handleChange}
              required
              type="text"
              placeholder="John"
              autoComplete="given-name"
              autoFocus
            />
          </div>

          <div class="form-group">
            <label htmlFor="lastName">Last Name</label>
            <input
              id="lastName"
              name="lastName"
              value={formData.lastName}
              onChange={handleChange}
              required
              type="text"
              placeholder="Doe"
              autoComplete="family-name"
            />
          </div>
        </div>

        <div class="form-group">
          <label htmlFor="email">Email</label>
          <input
            id="email"
            name="email"
            value={formData.email}
            onChange={handleChange}
            required
            type="email"
            placeholder="john.doe@example.com"
            autoComplete="email"
          />
        </div>

        <div class="form-row">
          <div class="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              name="password"
              type="password"
              value={formData.password}
              onChange={handleChange}
              required
              minLength={8}
              placeholder="••••••••"
              autoComplete="new-password"
            />
            <div class="password-strength-meter">
              <div 
                class="password-strength-bar" 
                style={{
                  width: `${passwordStrength * 25}%`,
                  backgroundColor: passwordStrength < 2 ? '#e74c3c' : passwordStrength < 4 ? '#f39c12' : '#2ecc71',
                  transition: 'width 0.3s, background-color 0.3s'
                }}
              />
            </div>
          </div>

          <div class="form-group">
            <label htmlFor="confirmPassword">Confirm Password</label>
            <input
              id="confirmPassword"
              name="confirmPassword"
              type="password"
              value={formData.confirmPassword}
              onChange={handleChange}
              required
              minLength={8}
              placeholder="••••••••"
              autoComplete="new-password"
            />
          </div>
        </div>

        <div class="form-group">
          <label>I am a</label>
          <div>
            {ROLE_OPTIONS.map((option) => (
              <div
                key={option.value}
                class={`role-selector ${formData.role === option.value ? 'selected' : ''}`}
                onClick={() => {
                  setFormData(prev => ({
                    ...prev,
                    role: option.value as Role,
                    department: option.value === 'teacher' ? prev.department : undefined
                  }));
                  setShowRoleFields({
                    teacher: option.value === 'teacher',
                    headteacher: option.value === 'headteacher'
                  });
                }}
              >
                <h3>{option.label}</h3>
                <p>{option.description}</p>
              </div>
            ))}
          </div>
        </div>

        {(showRoleFields.teacher) && (
          <div class="form-group">
            <label htmlFor="department">Department</label>
            <select
              id="department"
              name="department"
              value={formData.department || ''}
              onChange={handleChange}
              required={showRoleFields.teacher}
            >
              <option value="">Select Department</option>
              <option value="mathematics">Mathematics</option>
              <option value="science">Science</option>
              <option value="english">English</option>
              <option value="history">History</option>
            </select>
          </div>
        )}

        <button 
          type="submit" 
          class="submit-button" 
          disabled={loading}
        >
          {loading ? 'Creating Account...' : 'Create Account'}
        </button>
        
        <div class="form-footer">
          Already have an account? <Link to="/login">Log in</Link>
        </div>
      </form>
    </div>
  );
}

export default Register;
