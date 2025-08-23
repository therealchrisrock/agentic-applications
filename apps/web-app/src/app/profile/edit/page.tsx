import { ProfileEditServer } from "./ProfileEditServer";

interface ProfileEditPageProps {
  searchParams: { section?: string };
}

export default function ProfileEditPage({ searchParams }: ProfileEditPageProps) {
  const section = searchParams.section || 'personal';
  
  return <ProfileEditServer section={section} />;
}