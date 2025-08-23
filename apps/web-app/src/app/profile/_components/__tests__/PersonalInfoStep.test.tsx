/**
 * Component tests for PersonalInfoStep
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { PersonalInfoStep } from '../PersonalInfoStep';
import { type ProfileSetupData } from '../../types';

// Mock the UI library
vi.mock('@agentic-applications/ui', () => ({
  Button: ({ children, ...props }: any) => <button {...props}>{children}</button>,
}));

describe('PersonalInfoStep', () => {
  const mockUpdateData = vi.fn();
  const mockOnNext = vi.fn();
  const mockOnPrevious = vi.fn();

  const defaultData: ProfileSetupData = {
    personalInfo: {
      fullName: '',
      email: '',
      phoneNumber: '',
      location: '',
      website: '',
      linkedin: '',
      github: '',
      summary: '',
    },
    education: [],
    workExperience: [],
    skills: [],
    certifications: [],
  };

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders all form fields', () => {
    render(
      <PersonalInfoStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    expect(screen.getByLabelText(/full name/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/email address/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/phone number/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/location/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/website/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/linkedin profile/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/github profile/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/professional summary/i)).toBeInTheDocument();
  });

  it('displays pre-filled data', () => {
    const filledData: ProfileSetupData = {
      ...defaultData,
      personalInfo: {
        fullName: 'John Doe',
        email: 'john@example.com',
        phoneNumber: '+1-555-0123',
        location: 'San Francisco, CA',
        website: 'https://johndoe.com',
        linkedin: 'https://linkedin.com/in/johndoe',
        github: 'https://github.com/johndoe',
        summary: 'Experienced software engineer',
      },
    };

    render(
      <PersonalInfoStep
        data={filledData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    expect(screen.getByDisplayValue('John Doe')).toBeInTheDocument();
    expect(screen.getByDisplayValue('john@example.com')).toBeInTheDocument();
    expect(screen.getByDisplayValue('+1-555-0123')).toBeInTheDocument();
    expect(screen.getByDisplayValue('San Francisco, CA')).toBeInTheDocument();
    expect(screen.getByDisplayValue('https://johndoe.com')).toBeInTheDocument();
    expect(screen.getByDisplayValue('https://linkedin.com/in/johndoe')).toBeInTheDocument();
    expect(screen.getByDisplayValue('https://github.com/johndoe')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Experienced software engineer')).toBeInTheDocument();
  });

  it('updates data when fields are changed', async () => {
    const user = userEvent.setup();

    render(
      <PersonalInfoStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const nameField = screen.getByLabelText(/full name/i);
    
    await user.type(nameField, 'John Doe');

    // Wait for the effect to call updateData
    await waitFor(() => {
      expect(mockUpdateData).toHaveBeenCalledWith('personalInfo', 
        expect.objectContaining({
          fullName: 'John Doe',
        })
      );
    });
  });

  it('calls onNext when form is submitted with valid data', async () => {
    const user = userEvent.setup();

    render(
      <PersonalInfoStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    // Fill required fields
    await user.type(screen.getByLabelText(/full name/i), 'John Doe');
    await user.type(screen.getByLabelText(/email address/i), 'john@example.com');

    const submitButton = screen.getByText(/continue to education/i);
    await user.click(submitButton);

    expect(mockOnNext).toHaveBeenCalled();
  });

  it('prevents form submission when required fields are empty', async () => {
    const user = userEvent.setup();

    render(
      <PersonalInfoStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const submitButton = screen.getByText(/continue to education/i);
    await user.click(submitButton);

    // onNext should not be called because form validation should prevent it
    expect(mockOnNext).not.toHaveBeenCalled();
  });

  it('shows required field indicators', () => {
    render(
      <PersonalInfoStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    expect(screen.getByText(/full name \*/i)).toBeInTheDocument();
    expect(screen.getByText(/email address \*/i)).toBeInTheDocument();
  });

  it('updates all form fields independently', async () => {
    const user = userEvent.setup();

    render(
      <PersonalInfoStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    // Test all fields
    const fields = [
      { label: /full name/i, value: 'John Doe', field: 'fullName' },
      { label: /email address/i, value: 'john@example.com', field: 'email' },
      { label: /phone number/i, value: '+1-555-0123', field: 'phoneNumber' },
      { label: /location/i, value: 'San Francisco, CA', field: 'location' },
      { label: /website/i, value: 'https://johndoe.com', field: 'website' },
      { label: /linkedin profile/i, value: 'https://linkedin.com/in/johndoe', field: 'linkedin' },
      { label: /github profile/i, value: 'https://github.com/johndoe', field: 'github' },
      { label: /professional summary/i, value: 'Experienced engineer', field: 'summary' },
    ];

    for (const { label, value, field } of fields) {
      const input = screen.getByLabelText(label);
      await user.clear(input);
      await user.type(input, value);

      await waitFor(() => {
        expect(mockUpdateData).toHaveBeenCalledWith('personalInfo',
          expect.objectContaining({
            [field]: value,
          })
        );
      });
    }
  });

  it('handles form submission with Enter key', async () => {
    const user = userEvent.setup();

    render(
      <PersonalInfoStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    // Fill required fields
    const nameField = screen.getByLabelText(/full name/i);
    await user.type(nameField, 'John Doe');
    
    const emailField = screen.getByLabelText(/email address/i);
    await user.type(emailField, 'john@example.com');

    // Submit with Enter key
    await user.keyboard('{Enter}');

    expect(mockOnNext).toHaveBeenCalled();
  });

  it('shows proper placeholder text', () => {
    render(
      <PersonalInfoStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    expect(screen.getByPlaceholderText(/city, state\/country/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/https:\/\/yourwebsite\.com/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/https:\/\/linkedin\.com\/in\/yourprofile/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/https:\/\/github\.com\/yourusername/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/write a brief professional summary/i)).toBeInTheDocument();
  });

  it('maintains focus and accessibility', () => {
    render(
      <PersonalInfoStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const nameField = screen.getByLabelText(/full name/i);
    expect(nameField).toHaveAttribute('required');

    const emailField = screen.getByLabelText(/email address/i);
    expect(emailField).toHaveAttribute('type', 'email');
    expect(emailField).toHaveAttribute('required');

    const phoneField = screen.getByLabelText(/phone number/i);
    expect(phoneField).toHaveAttribute('type', 'tel');

    const websiteField = screen.getByLabelText(/website/i);
    expect(websiteField).toHaveAttribute('type', 'url');

    const linkedinField = screen.getByLabelText(/linkedin profile/i);
    expect(linkedinField).toHaveAttribute('type', 'url');

    const githubField = screen.getByLabelText(/github profile/i);
    expect(githubField).toHaveAttribute('type', 'url');
  });

  it('handles large summary text', async () => {
    const user = userEvent.setup();
    const longSummary = 'A'.repeat(1000);

    render(
      <PersonalInfoStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const summaryField = screen.getByLabelText(/professional summary/i);
    await user.type(summaryField, longSummary);

    await waitFor(() => {
      expect(mockUpdateData).toHaveBeenCalledWith('personalInfo',
        expect.objectContaining({
          summary: longSummary,
        })
      );
    });
  });
});