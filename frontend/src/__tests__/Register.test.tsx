import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import Register from '../pages/Register';
import '@testing-library/jest-dom';

// Create mocks first
const mockNavigate = jest.fn();
const mockPost = jest.fn();
const mockSaveAuth = jest.fn();

// Mock react-router-dom with proper hoisting
jest.mock('react-router-dom', () => {
  const original = jest.requireActual('react-router-dom');
  return {
    ...original,
    useNavigate: () => mockNavigate,
    Link: ({ children, to }: { children: React.ReactNode; to: string }) => (
      <a href={to} data-testid="mock-link">
        {children}
      </a>
    ),
  };
});

// Mock API and auth modules
jest.mock('../api', () => ({
  post: mockPost,
}));

jest.mock('../auth', () => ({
  saveAuth: mockSaveAuth,
}));

describe('Register Component', () => {
  beforeEach(() => {
    // Clear all mocks before each test
    jest.clearAllMocks();
    
    // Mock the API response
    mockPost.mockResolvedValue({
      data: {
        access_token: 'test-token',
        user: { id: 1, email: 'test@example.com', role: 'student' }
      }
    });
  });

  const renderComponent = () => {
    return render(
      <MemoryRouter>
        <Register />
      </MemoryRouter>
    );
  };

  const fillForm = (role: 'student' | 'teacher' | 'headteacher') => {
    // Fill in basic information
    fireEvent.change(screen.getByLabelText(/first name/i), { 
      target: { value: 'John' } 
    });
    fireEvent.change(screen.getByLabelText(/last name/i), { 
      target: { value: 'Doe' } 
    });
    fireEvent.change(screen.getByLabelText(/email/i), { 
      target: { value: 'john.doe@example.com' } 
    });
    fireEvent.change(screen.getByLabelText(/password/i), { 
      target: { value: 'Password123!' } 
    });
    fireEvent.change(screen.getByLabelText(/confirm password/i), { 
      target: { value: 'Password123!' } 
    });

    // Select role
    const roleButton = screen.getByText(role === 'student' ? 'Student' : 
                                      role === 'teacher' ? 'Teacher' : 'Head Teacher');
    fireEvent.click(roleButton);

    // Fill role-specific fields
    if (role === 'student') {
      fireEvent.change(screen.getByLabelText(/teacher's email/i), { 
        target: { value: 'teacher@example.com' } 
      });
    } else {
      fireEvent.change(screen.getByLabelText(role === 'teacher' ? 'Department' : 'Head of Department'), { 
        target: { value: 'mathematics' } 
      });
    }
  };

  test('renders registration form', () => {
    renderComponent();
    
    // Check if the form elements are rendered
    expect(screen.getByText(/create your account/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/first name/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/last name/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/email/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/confirm password/i)).toBeInTheDocument();
    expect(screen.getByText(/i am a/i)).toBeInTheDocument();
    
    // Check if role options are rendered
    expect(screen.getByText('Student')).toBeInTheDocument();
    expect(screen.getByText('Teacher')).toBeInTheDocument();
    expect(screen.getByText('Head Teacher')).toBeInTheDocument();
  });

  test('shows student-specific fields when student role is selected', () => {
    renderComponent();
    
    // Initially, student fields should be visible
    expect(screen.getByLabelText(/teacher's email/i)).toBeInTheDocument();
    
    // Select teacher role
    fireEvent.click(screen.getByText('Teacher'));
    
    // Student fields should be hidden, teacher fields should be visible
    expect(screen.queryByLabelText(/teacher's email/i)).not.toBeInTheDocument();
    expect(screen.getByLabelText(/department/i)).toBeInTheDocument();
  });

  test('shows headteacher-specific fields when headteacher role is selected', () => {
    renderComponent();
    
    // Select headteacher role
    fireEvent.click(screen.getByText('Head Teacher'));
    
    // Check for headteacher-specific options
    const departmentSelect = screen.getByLabelText(/head of department/i);
    expect(departmentSelect).toBeInTheDocument();
    expect(screen.getByText(/all departments/i)).toBeInTheDocument();
  });

  test('validates required fields', async () => {
    renderComponent();
    
    // Try to submit empty form
    fireEvent.click(screen.getByRole('button', { name: /create account/i }));
    
    // Check for validation errors
    const requiredFields = await screen.findAllByText(/required/i);
    expect(requiredFields.length).toBeGreaterThan(0);
  });

  test('validates password match', async () => {
    renderComponent();
    
    // Fill in basic info
    fireEvent.change(screen.getByLabelText(/first name/i), {
      target: { value: 'John' }
    });
    fireEvent.change(screen.getByLabelText(/last name/i), {
      target: { value: 'Doe' }
    });
    fireEvent.change(screen.getByLabelText(/email/i), {
      target: { value: 'john.doe@example.com' }
    });
    
    // Fill in passwords that don't match
    fireEvent.change(screen.getByLabelText(/password/i), {
      target: { value: 'Password123!' }
    });
    fireEvent.change(screen.getByLabelText(/confirm password/i), {
      target: { value: 'Different123!' }
    });
    
    fireEvent.click(screen.getByRole('button', { name: /create account/i }));
    
    // Check for password mismatch error
    expect(await screen.findByText(/passwords do not match/i)).toBeInTheDocument();
  });

  test('submits the form with student data', async () => {
    renderComponent();
    
    // Fill in basic info
    fireEvent.change(screen.getByLabelText(/first name/i), {
      target: { value: 'John' }
    });
    fireEvent.change(screen.getByLabelText(/last name/i), {
      target: { value: 'Doe' }
    });
    fireEvent.change(screen.getByLabelText(/email/i), {
      target: { value: 'john.doe@example.com' }
    });
    fireEvent.change(screen.getByLabelText(/password/i), {
      target: { value: 'Password123!' }
    });
    fireEvent.change(screen.getByLabelText(/confirm password/i), {
      target: { value: 'Password123!' }
    });
    
    // Select student role (should be selected by default)
    fireEvent.change(screen.getByLabelText(/teacher's email/i), {
      target: { value: 'teacher@example.com' }
    });

    // Submit the form
    fireEvent.click(screen.getByRole('button', { name: /create account/i }));

    // Check if the API was called with the correct data
    await waitFor(() => {
      expect(mockPost).toHaveBeenCalledWith('/auth/register', {
        username: 'john.doe',
        email: 'john.doe@example.com',
        password: 'Password123!',
        role: 'student',
        first_name: 'John',
        last_name: 'Doe',
        teacher_email: 'teacher@example.com'
      });
    });

    // Check if navigation occurred
    expect(mockNavigate).toHaveBeenCalledWith('/');
  });

  test('handles API errors', async () => {
    // Mock API error
    mockPost.mockRejectedValueOnce({
      response: {
        data: { message: 'Email already registered' }
      }
    });

    renderComponent();
    
    // Fill in the form
    fireEvent.change(screen.getByLabelText(/first name/i), {
      target: { value: 'John' }
    });
    fireEvent.change(screen.getByLabelText(/last name/i), {
      target: { value: 'Doe' }
    });
    fireEvent.change(screen.getByLabelText(/email/i), {
      target: { value: 'john.doe@example.com' }
    });
    fireEvent.change(screen.getByLabelText(/password/i), {
      target: { value: 'Password123!' }
    });
    fireEvent.change(screen.getByLabelText(/confirm password/i), {
      target: { value: 'Password123!' }
    });
    
    // Select teacher role
    fireEvent.click(screen.getByText('Teacher'));
    fireEvent.change(screen.getByLabelText(/department/i), {
      target: { value: 'mathematics' }
    });

    // Submit the form
    fireEvent.click(screen.getByRole('button', { name: /create account/i }));

    // Check if error message is displayed
    expect(await screen.findByText(/email already registered/i)).toBeInTheDocument();
  });
});
