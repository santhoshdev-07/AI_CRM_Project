import { useEffect, useState } from "react";

import {
    DndContext,
    DragOverlay,
    PointerSensor,
    useSensor,
    useSensors,
    useDraggable,
    useDroppable,
} from "@dnd-kit/core";

import {
    getLeads,
    updateLeadStage,
} from "../../services/leadService";


const STAGES = [
    "NEW",
    "QUALIFIED",
    "PROPOSAL",
    "WON",
    "LOST",
];


// ========================================
// Lead Card
// ========================================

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
            transform: `translate3d(
                ${transform.x}px,
                ${transform.y}px,
                0
            )`,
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

                <h3>
                    {lead.name}
                </h3>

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
                    ₹
                    {Number(
                        lead.deal_value || 0
                    ).toLocaleString("en-IN")}
                </span>

                <span>
                    {lead.priority}
                </span>

            </div>

        </div>
    );
}


// ========================================
// Kanban Column
// ========================================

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

            <div className="column-header">

                <h2>
                    {stage}
                </h2>

                <span>
                    {leads.length}
                </span>

            </div>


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


// ========================================
// Kanban Board
// ========================================

function KanbanBoard() {

    const [leads, setLeads] = useState([]);

    const [activeLead, setActiveLead] =
        useState(null);

    const [loading, setLoading] =
        useState(true);

    const [error, setError] =
        useState(null);


    // ====================================
    // Drag configuration
    // ====================================

    const sensors = useSensors(
        useSensor(PointerSensor, {
            activationConstraint: {
                distance: 5,
            },
        })
    );


    // ====================================
    // Load leads from backend
    // ====================================

    useEffect(() => {

        const loadLeads = async () => {

            try {

                setLoading(true);

                const data =
                    await getLeads();

                console.log(
                    "Leads received:",
                    data
                );

                setLeads(data);

            } catch (error) {

                console.error(
                    "Error loading leads:",
                    error
                );

                setError(
                    "Unable to load leads."
                );

            } finally {

                setLoading(false);

            }

        };


        loadLeads();

    }, []);


    // ====================================
    // Drag Start
    // ====================================

    const handleDragStart = (event) => {

        const leadId =
            Number(event.active.id);


        const lead =
            leads.find(
                (lead) =>
                    lead.id === leadId
            );


        setActiveLead(
            lead || null
        );

    };


    // ====================================
    // Drag End
    // ====================================

    const handleDragEnd = async (event) => {

        const {
            active,
            over,
        } = event;


        setActiveLead(null);


        if (!over) {
            return;
        }


        const leadId =
            Number(active.id);


        const newStage =
            String(over.id);


        const lead =
            leads.find(
                (lead) =>
                    lead.id === leadId
            );


        if (!lead) {
            return;
        }


        // Nothing changed

        if (lead.stage === newStage) {
            return;
        }


        const oldStage =
            lead.stage;


        // =================================
        // Update UI immediately
        // =================================

        setLeads(
            (currentLeads) =>

                currentLeads.map(
                    (lead) =>

                        lead.id === leadId
                            ? {
                                ...lead,
                                stage: newStage,
                            }
                            : lead
                )
        );


        // =================================
        // Update backend
        // =================================

        try {

            await updateLeadStage(
                leadId,
                newStage
            );


            console.log(
                `Lead ${leadId} moved from ${oldStage} to ${newStage}`
            );

        } catch (error) {

            console.error(
                "Failed to update stage:",
                error
            );


            // =================================
            // Rollback UI
            // =================================

            setLeads(
                (currentLeads) =>

                    currentLeads.map(
                        (lead) =>

                            lead.id === leadId
                                ? {
                                    ...lead,
                                    stage: oldStage,
                                }
                                : lead
                    )
            );


            alert(
                "Failed to update lead stage."
            );

        }

    };


    // ====================================
    // Loading
    // ====================================

    if (loading) {

        return (
            <div className="loading">
                Loading leads...
            </div>
        );

    }


    // ====================================
    // Error
    // ====================================

    if (error) {

        return (
            <div className="error">
                {error}
            </div>
        );

    }


    // ====================================
    // UI
    // ====================================

    return (

        <div className="kanban-page">

            <div className="kanban-header">

                <h1>
                    Sales Pipeline
                </h1>

                <p>
                    Drag and drop leads between stages.
                </p>

            </div>


            <DndContext
                sensors={sensors}
                onDragStart={handleDragStart}
                onDragEnd={handleDragEnd}
            >

                <div className="kanban-board">

                    {STAGES.map((stage) => {

                        const stageLeads =
                            leads.filter(
                                (lead) =>
                                    lead.stage === stage
                            );


                        return (
                            <KanbanColumn
                                key={stage}
                                stage={stage}
                                leads={stageLeads}
                            />
                        );

                    })}

                </div>


                <DragOverlay>

                    {activeLead ? (
                        <LeadCard
                            lead={activeLead}
                        />
                    ) : null}

                </DragOverlay>

            </DndContext>

        </div>
    );
}


export default KanbanBoard;