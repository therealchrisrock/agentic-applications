/**
 * Component tests for EducationStep
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { EducationStep } from '../EducationStep';
import { type ProfileSetupData } from '../../types';

// Mock the UI library and icons
vi.mock('@agentic-applications/ui', () => ({
  Button: ({ children, ...props }: any) => <button {...props}>{children}</button>,
}));

vi.mock('@heroicons/react/24/outline', () => ({
  PlusIcon: () => <div data-testid="plus-icon">+</div>,
  TrashIcon: () => <div data-testid="trash-icon">×</div>,
}));

describe('EducationStep', () => {
  const mockUpdateData = vi.fn();
  const mockOnNext = vi.fn();
  const mockOnPrevious = vi.fn();

  const defaultData: ProfileSetupData = {
    personalInfo: {
      fullName: 'John Doe',
      email: 'john@example.com',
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

  const dataWithEducation: ProfileSetupData = {
    ...defaultData,
    education: [
      {
        id: '1',
        institution: 'Stanford University',
        degree: 'Bachelor of Science',
        fieldOfStudy: 'Computer Science',
        startDate: '2018-09',
        endDate: '2022-06',
        isCurrent: false,
        description: 'Focused on algorithms and software engineering',
        gpa: '3.8',
      },
    ],
  };

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders empty state when no education entries exist', () => {
    render(
      <EducationStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    expect(screen.getByText(/no education entries yet/i)).toBeInTheDocument();
    expect(screen.getByText(/add your first education entry/i)).toBeInTheDocument();
  });

  it('renders education entries when they exist', () => {
    render(
      <EducationStep
        data={dataWithEducation}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    expect(screen.getByDisplayValue('Stanford University')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Bachelor of Science')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Computer Science')).toBeInTheDocument();
    expect(screen.getByDisplayValue('3.8')).toBeInTheDocument();
  });

  it('adds new education entry when add button is clicked', async () => {
    const user = userEvent.setup();

    render(
      <EducationStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const addButton = screen.getByText(/add education/i);
    await user.click(addButton);

    await waitFor(() => {
      expect(mockUpdateData).toHaveBeenCalledWith('education',
        expect.arrayContaining([
          expect.objectContaining({
            institution: '',
            degree: '',
            fieldOfStudy: '',
          })
        ])
      );
    });
  });

  it('removes education entry when delete button is clicked', async () => {
    const user = userEvent.setup();

    render(
      <EducationStep
        data={dataWithEducation}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const deleteButton = screen.getByTestId('trash-icon').closest('button');
    expect(deleteButton).toBeInTheDocument();
    
    if (deleteButton) {
      await user.click(deleteButton);
    }

    await waitFor(() => {
      expect(mockUpdateData).toHaveBeenCalledWith('education', []);
    });
  });

  it('updates education entry when fields are changed', async () => {
    const user = userEvent.setup();

    render(
      <EducationStep
        data={dataWithEducation}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const institutionField = screen.getByDisplayValue('Stanford University');
    await user.clear(institutionField);
    await user.type(institutionField, 'MIT');

    await waitFor(() => {
      expect(mockUpdateData).toHaveBeenCalledWith('education',
        expect.arrayContaining([
          expect.objectContaining({
            institution: 'MIT',
          })
        ])
      );
    });
  });

  it('handles current education checkbox', async () => {
    const user = userEvent.setup();

    render(
      <EducationStep
        data={dataWithEducation}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const currentCheckbox = screen.getByLabelText(/i am currently studying here/i);
    await user.click(currentCheckbox);

    await waitFor(() => {
      expect(mockUpdateData).toHaveBeenCalledWith('education',
        expect.arrayContaining([
          expect.objectContaining({
            isCurrent: true,
          })
        ])
      );
    });
  });

  it('disables end date when current checkbox is checked', async () => {
    const user = userEvent.setup();

    render(
      <EducationStep
        data={dataWithEducation}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const currentCheckbox = screen.getByLabelText(/i am currently studying here/i);
    const endDateField = screen.getByLabelText(/end date/i);

    expect(endDateField).not.toBeDisabled();

    await user.click(currentCheckbox);

    await waitFor(() => {
      expect(endDateField).toBeDisabled();
    });
  });

  it('validates required fields', () => {
    render(
      <EducationStep
        data={dataWithEducation}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const institutionField = screen.getByLabelText(/institution \*/i);
    expect(institutionField).toHaveAttribute('required');
  });

  it('handles multiple education entries', async () => {
    const user = userEvent.setup();

    render(
      <EducationStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    // Add first education
    const addButton = screen.getByText(/add education/i);
    await user.click(addButton);

    // Add second education
    await user.click(addButton);

    await waitFor(() => {
      expect(mockUpdateData).toHaveBeenLastCalledWith('education',
        expect.arrayContaining([
          expect.objectContaining({ institution: '' }),
          expect.objectContaining({ institution: '' }),
        ])
      );
    });

    // Should show both education entries
    expect(screen.getByText(/education 1/i)).toBeInTheDocument();
    expect(screen.getByText(/education 2/i)).toBeInTheDocument();
  });

  it('calls onNext when continue button is clicked', async () => {
    const user = userEvent.setup();

    render(
      <EducationStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const continueButton = screen.getByText(/continue to work experience/i);
    await user.click(continueButton);

    expect(mockOnNext).toHaveBeenCalled();
  });

  it('calls onPrevious when previous button is clicked', async () => {
    const user = userEvent.setup();

    render(
      <EducationStep
        data={defaultData}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const previousButton = screen.getByText(/previous/i);
    await user.click(previousButton);

    expect(mockOnPrevious).toHaveBeenCalled();
  });

  it('shows proper form structure for education entry', () => {
    render(
      <EducationStep
        data={dataWithEducation}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    // Check all expected form fields are present
    expect(screen.getByLabelText(/institution \*/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/degree/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/field of study/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/start date/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/end date/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/gpa/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/description/i)).toBeInTheDocument();
  });

  it('shows proper placeholders', () => {
    render(
      <EducationStep
        data={dataWithEducation}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    expect(screen.getByPlaceholderText(/e\.g\., bachelor of science, master's, phd/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/e\.g\., computer science, business administration/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/e\.g\., 3\.8\/4\.0/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/describe your studies, achievements/i)).toBeInTheDocument();
  });

  it('handles form submission', async () => {
    const user = userEvent.setup();

    render(
      <EducationStep
        data={dataWithEducation}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    // Submit form with Enter key
    const form = screen.getByRole('form') || screen.getByTestId('education-form') || document.querySelector('form');
    if (form) {
      fireEvent.submit(form);
    }

    expect(mockOnNext).toHaveBeenCalled();
  });

  it('updates description field', async () => {
    const user = userEvent.setup();

    render(
      <EducationStep
        data={dataWithEducation}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const descriptionField = screen.getByLabelText(/description/i);
    const newDescription = 'Updated description about my studies';
    
    await user.clear(descriptionField);
    await user.type(descriptionField, newDescription);

    await waitFor(() => {
      expect(mockUpdateData).toHaveBeenCalledWith('education',
        expect.arrayContaining([
          expect.objectContaining({
            description: newDescription,
          })
        ])
      );
    });
  });

  it('handles date inputs correctly', async () => {
    const user = userEvent.setup();

    render(
      <EducationStep
        data={dataWithEducation}
        updateData={mockUpdateData}
        onNext={mockOnNext}
        onPrevious={mockOnPrevious}
      />
    );

    const startDateField = screen.getByLabelText(/start date/i);
    expect(startDateField).toHaveAttribute('type', 'month');

    const endDateField = screen.getByLabelText(/end date/i);
    expect(endDateField).toHaveAttribute('type', 'month');

    await user.clear(startDateField);
    await user.type(startDateField, '2020-09');

    await waitFor(() => {
      expect(mockUpdateData).toHaveBeenCalledWith('education',
        expect.arrayContaining([
          expect.objectContaining({
            startDate: '2020-09',
          })
        ])
      );
    });
  });
});