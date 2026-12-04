import { useState } from 'react';
import { useReference } from '../../context/ReferenceContext';
import PageHeader from '../../components/common/PageHeader';
import PackageFilters from '../../components/common/PackageFilters';
import { Input, Select } from '../../components/common/Fields';
import LayerProgress from '../../components/progress/LayerProgress';
import ProgressChart from '../../components/progress/ProgressChart';

export default function Progress() {
  const { packages, layers } = useReference();
  const [package_id, set_package] = useState(String(packages[0]?.id || ''));
  const [layer_id, set_layer] = useState(String(layers[0]?.id || ''));
  const [report_date, set_date] = useState('');
  return <div className="stack"><PageHeader title="Progress monitoring" description="Actual progress comes exclusively from approved inspection segments." />
    <PackageFilters package_id={package_id} on_package={set_package} all_packages={false}>
      <Select label="Chart layer" value={layer_id} onChange={(event) => set_layer(event.target.value)}>
        {layers.map((layer) => <option key={layer.id} value={layer.id}>{layer.code}</option>)}
      </Select><Input label="Reporting date" type="date" value={report_date} onChange={(event) => set_date(event.target.value)} />
    </PackageFilters><LayerProgress package_id={package_id} report_date={report_date} />
    <ProgressChart package_id={package_id} layer_id={layer_id} report_date={report_date} />
  </div>;
}
