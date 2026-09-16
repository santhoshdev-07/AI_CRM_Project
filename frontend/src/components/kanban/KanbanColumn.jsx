import { useDroppable } from "@dnd-kit/core";
import LeadCard from "./LeadCard";

function KanbanColumn({ stage, leads }) {

    const {
        setNodeRef,
        isOver,
    } = useDroppable({
        id: stage,
    });

    return (
        <div
            ref={setNodeRef}
            className={`kanban-column ${
                isOver ? "column-over" : ""
            }`}
        >

            {/* Column Header */}

            <div className="column-header">

                <h2>
                    {stage}
                </h2>

                <span>
                    {leads.length}
                </span>

            </div>


            {/* Leads */}

            <div className="column-body">

                {leads.map((lead) => (

                    <LeadCard
                        key={lead.id}
                        lead={lead}
                    />

                ))}

            </div>

        </div>
    );
}

export default KanbanColumn;