import { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useReference } from '../../context/ReferenceContext';
import PageHeader from '../../components/common/PageHeader';
import PackageFilters from '../../components/common/PackageFilters';
import StripWorkspace from '../../components/progress/StripWorkspace';

export default function Strip() {
  const { packages } = useReference();
  const [params] = useSearchParams();
  const [package_id, set_package] = useState(params.get('package') || String(packages[0]?.id || ''));
  const package_row = packages.find((row) => row.id === Number(package_id));
  const start = Number(params.get('start'));
  const end = Number(params.get('end'));
  const initial = package_row && package_id === params.get('package') && start >= package_row.start && end <= package_row.end && end > start ? [start, end] : null;
  return <div className="stack"><PageHeader title="Chainage strip" description="Effective construction status across the package and its configured layers." />
    <PackageFilters package_id={package_id} on_package={set_package} all_packages={false} />
    {package_row ? <StripWorkspace key={package_id} package_row={package_row} initial={initial} /> : <p className="empty-state">Select an assigned package.</p>}
  </div>;
}
