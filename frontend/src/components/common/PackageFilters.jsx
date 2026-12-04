import { useEffect } from 'react';
import { useReference } from '../../context/ReferenceContext';
import { Select } from './Fields';

export default function PackageFilters({ package_id, layer_id, on_package, on_layer, all_packages = true, children }) {
  const { packages, layers } = useReference();
  useEffect(() => {
    if (package_id && !packages.some((row) => row.id === Number(package_id))) {
      const active = packages.find((row) => row.kind === 'PANEL') || packages[0];
      on_package(all_packages ? '' : String(active?.id || ''));
    }
  }, [package_id, packages, on_package, all_packages]);
  return <div className="filter-bar"><Select label="Package" value={package_id} onChange={(event) => on_package(event.target.value)}>
    {all_packages && <option value="">All assigned packages</option>}
    {packages.map((row) => <option key={row.id} value={row.id}>{row.code} · {row.name}</option>)}
  </Select>{on_layer && <Select label="Layer" value={layer_id} onChange={(event) => on_layer(event.target.value)}>
    <option value="">All layers</option>{layers.map((row) => <option key={row.id} value={row.id}>{row.code} · {row.name}</option>)}
  </Select>}{children}</div>;
}
