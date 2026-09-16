import { useDraggable } from "@dnd-kit/core";

function LeadCard({ lead }) {

    const {
        attributes,
        listeners,
        setNodeRef,
        transform,
    } = useDraggable({
        id: lead.id,
    });

    const style = transform
        ? {
              transform: `translate3d(${transform.x}px, ${transform.y}px, 0)`,
          }
        : undefined;

    return (
        <div
            ref={setNodeRef}
            style={style}
            {...listeners}
            {...attributes}
            className="lead-card"
        >
            <div className="lead-card-header">

                <h3>{lead.name}</h3>

                <span>
                    #{lead.id}
                </span>

            </div>

            {lead.company_name && (
                <p className="company">
                    {lead.company_name}
                </p>
            )}

            {lead.job_title && (
                <p className="job-title">
                    {lead.job_title}
                </p>
            )}

            {lead.email && (
                <p className="email">
                    {lead.email}
                </p>
            )}

            <div className="lead-card-footer">

                <span>
                    ₹{Number(lead.deal_value || 0).toLocaleString("en-IN")}
                </span>

                <span>
                    {lead.priority}
                </span>

            </div>

        </div>
    );
}

export default LeadCard;