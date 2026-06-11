import type { IOmnichannelRoom } from '@rocket.chat/core-typings';
import { Box, Dropdown, Option } from '@rocket.chat/fuselage';
import type { Keys as IconName } from '@rocket.chat/icons';
import { HeaderToolbarAction } from '@rocket.chat/ui-client';
import { memo, useRef } from 'react';
import { useTranslation } from 'react-i18next';

import { useDropdownVisibility } from './hooks/useDropdownVisibility';
import type { QuickActionsActionOptions } from '../../../lib/quickActions';

type QuickActionOptionsProps = {
	options: QuickActionsActionOptions;
	action: (id: string) => void;
	room: IOmnichannelRoom;
	icon: IconName;
	title: string;
};

const QuickActionOptions = ({ options, room, action, icon, title, ...props }: QuickActionOptionsProps) => {
	const { t } = useTranslation();
	const reference = useRef(null);
	const target = useRef(null);
	const { isVisible, toggle } = useDropdownVisibility({ reference, target });

	const handleClick = (id: string) => (): void => {
		toggle();
		action(id);
	};

	return (
		<>
			<HeaderToolbarAction ref={reference} icon={icon} title={title} onClick={() => toggle()} secondary={isVisible} {...props} />
			{isVisible && (
				<Dropdown reference={reference} ref={target}>
					<Box is='ul' role='listbox' aria-label={title}>
						{options.map(({ id, label, validate }) => {
							const { value: valid = true, tooltip } = validate?.(room) || {};
							return (
								<Option
									key={id}
									role='option'
									onClick={handleClick(id)}
									disabled={!valid}
									title={!valid && tooltip ? t(tooltip) : undefined}
								>
									<Box fontScale='p2m' minWidth='180px'>
										{t(label)}
									</Box>
								</Option>
							);
						})}
					</Box>
				</Dropdown>
			)}
		</>
	);
};

export default memo(QuickActionOptions);
