import { Link } from 'react-router-dom';
import PageHeader from '../components/common/PageHeader';

export default function NotFound() {
  return <section className="stack"><PageHeader title="Page not found" description="This address does not match an application page." />
    <Link className="text-link" to="/dashboard">Return to dashboard</Link></section>;
}
