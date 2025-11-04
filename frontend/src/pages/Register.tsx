import { useState, useEffect } from "preact/hooks";
import { useNavigate } from "react-router-dom";
import styled from "styled-components";
import api from "../api";
import { saveAuth } from "../auth";

interface Teacher {
  id: number;
  email: string;
  first_name: string;
  last_name: string;
}

// Types
type Role = 'student' | 'teacher' | 'headteacher';

interface FormData {
  firstName: string;
  lastName: string;
  email: string;
  password: string;
  confirmPassword: string;
  role: Role;
  department?: string;
  teacherId?: number;
}

interface ShowRoleFields {
  student: boolean;
  teacher: boolean;
  headteacher: boolean;
}

// Role descriptions for the registration form
const ROLE_DESCRIPTIONS = {
  student: "Access learning materials, submit assignments, and track progress",
  teacher: "Create and manage classes, grade assignments, and track student progress",
  headteacher: "Manage teachers and students, view school-wide reports, and oversee classes"
};

// Role options with labels and descriptions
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

// Styled components
const FormContainer = styled.div`
  max-width: 800px;
  margin: 2rem auto;
  padding: 2rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
`;

const FormTitle = styled.h1`
  text-align: center;
  color: #333;
  margin-bottom: 2rem;
`;

const FormRow = styled.div`
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
  
  @media (max-width: 600px) {
    flex-direction: column;
    gap: 0;
  }
`;

const FormGroup = styled.div`
  flex: 1;
  margin-bottom: 1rem;
  
  label {
    display: block;
    margin-bottom: 0.5rem;
    color: #555;
    font-weight: 500;
  }
  
  input, select {
    width: 100%;
    padding: 0.75rem;
    border: 1px solid #ddd;
    border-radius: 4px;
    font-size: 1rem;
    transition: border-color 0.2s;
    
    &:focus {
      outline: none;
      border-color: #4a90e2;
      box-shadow: 0 0 0 2px rgba(74, 144, 226, 0.2);
    }
  }
  
  .error {
    color: #e74c3c;
    font-size: 0.875rem;
    margin-top: 0.25rem;
  }
`;

const RoleCard = styled.div<{ selected: boolean }>`
  padding: 1.5rem;
  border: 2px solid ${props => props.selected ? '#4a90e2' : '#e0e0e0'};
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  margin-bottom: 1rem;
  background: ${props => props.selected ? '#f8fafd' : 'white'};
  
  &:hover {
    border-color: #4a90e2;
    background: #f8fafd;
  }
  
  h3 {
    margin: 0 0 0.5rem;
    color: #333;
  }
  
  p {
    margin: 0;
    color: #666;
    font-size: 0.9rem;
  }
`;

const SubmitButton = styled.button`
  width: 100%;
  padding: 0.75rem;
  background-color: #4a90e2;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.2s;
  margin-top: 1rem;
  
  &:hover {
    background-color: #357abd;
  }
  
  &:disabled {
    background-color: #a0c4f3;
    cursor: not-allowed;
  }
`;

const PasswordStrengthMeter = styled.div`
  height: 4px;
  background: #e0e0e0;
  border-radius: 2px;
  margin-top: 0.5rem;
  overflow: hidden;
`;

const PasswordStrengthBar = styled.div<{ strength: number }>`
  height: 100%;
  width: ${props => props.strength * 25}%;
  background-color: ${props => 
    props.strength < 2 ? '#e74c3c' : 
    props.strength < 4 ? '#f39c12' : '#2ecc71'};
  transition: width 0.3s, background-color 0.3s;
`;

export default function Register() {
  const [formData, setFormData] = useState<FormData>({
    firstName: "",
    lastName: "",
    email: "",
    password: "",
    confirmPassword: "",
    role: "student",
    department: "",
    teacherId: undefined
  });
  
  const [teachers, setTeachers] = useState<Teacher[]>([]);
  
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [passwordStrength, setPasswordStrength] = useState(0);
  const [showRoleFields, setShowRoleFields] = useState<ShowRoleFields>({
    student: true,
    teacher: false,
    headteacher: false
  });
  
  const navigate = useNavigate();

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.currentTarget;
    
    setFormData((prev: FormData) => ({
      ...prev,
      [name]: name === 'teacherId' ? parseInt(value, 10) : value
    }));

    // Calculate password strength
    if (name === 'password') {
      let strength = 0;
      if (value.length >= 8) strength++;
      if (value.length >= 12) strength++;
      if (/[A-Z]/.test(value)) strength++;
      if (/[0-9]/.test(value)) strength++;
      if (/[^A-Za-z0-9]/.test(value)) strength++;
      setPasswordStrength(Math.min(strength, 4));
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    if (formData.password !== formData.confirmPassword) {
      setError("Passwords do not match");
      setLoading(false);
      return;
    }

    // Prepare registration data
    const registrationData = {
      username: `${formData.firstName.toLowerCase()}.${formData.lastName.toLowerCase()}`,
      email: formData.email,
      password: formData.password,
      role: formData.role,
      first_name: formData.firstName,
      last_name: formData.lastName,
      ...(formData.role === 'student' && formData.teacherId && { teacher_id: formData.teacherId }),
      ...(formData.role === 'teacher' && formData.department && { department: formData.department })
    };

    try {
      const res = await api.post("/auth/register", registrationData);
      const data = res.data;
      saveAuth(data.access_token, data.user);
      navigate("/");
    } catch (err: any) {
      setError(
        err?.response?.data?.message || 
        err?.message || 
        "Registration failed. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <FormContainer>
      <FormTitle>Create Your Account</FormTitle>
      
      {error && <div className="error" style={{ color: 'red', marginBottom: '1rem' }}>{error}</div>}
      
      <form onSubmit={handleSubmit}>
        <FormRow>
          <FormGroup>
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
          </FormGroup>

          <FormGroup>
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
          </FormGroup>
        </FormRow>

        <FormGroup>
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
        </FormGroup>

        <FormRow>
          <FormGroup>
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
            <PasswordStrengthMeter>
              <PasswordStrengthBar strength={passwordStrength} />
            </PasswordStrengthMeter>
          </FormGroup>

          <FormGroup>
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
          </FormGroup>
        </FormRow>

        <FormGroup>
          <label>I am a</label>
          <div>
            {ROLE_OPTIONS.map((option) => (
              <RoleCard
                key={option.value}
                selected={formData.role === option.value}
                onClick={() => {
                  setFormData(prev => ({
                    ...prev,
                    role: option.value as Role,
                    teacherEmail: option.value === 'student' ? prev.teacherEmail : undefined,
                    department: option.value !== 'student' ? prev.department : undefined
                  }));
                  setShowRoleFields({
                    student: option.value === 'student',
                    teacher: option.value === 'teacher',
                    headteacher: option.value === 'headteacher'
                  });
                }}
              >
                <h3>{option.label}</h3>
                <p>{option.description}</p>
              </RoleCard>
            ))}
          </div>
        </FormGroup>

        {showRoleFields.student && (
          <FormGroup>
            <label htmlFor="teacherId">Select Your Teacher</label>
            <select
              id="teacherId"
              name="teacherId"
              value={formData.teacherId || ''}
              onChange={handleChange}
              required={showRoleFields.student}
            >
              <option value="">Select a teacher</option>
              {teachers.map(teacher => (
                <option key={teacher.id} value={teacher.id}>
                  {teacher.first_name} {teacher.last_name} ({teacher.email})
                </option>
              ))}
            </select>
          </FormGroup>
        )}

        {(showRoleFields.teacher) && (
          <FormGroup>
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
          </FormGroup>
        )}

        <SubmitButton type="submit" disabled={loading}>
          {loading ? 'Creating Account...' : 'Create Account'}
        </SubmitButton>
        
        <div style={{ textAlign: 'center', marginTop: '1rem' }}>
          Already have an account? <a href="/login">Log in</a>
        </div>
      </form>
    </FormContainer>
  );
}
