"""Azure Functions app for processing road detections."""
import azure.functions as func
import logging
import json
from datetime import datetime

from process_detection import process_detection_event
from sync_device_telemetry import sync_device_telemetry

app = func.FunctionApp()

# Event Hub trigger for detection processing
@app.event_hub_message_trigger(
    arg_name="events",
    event_hub_name="detections",  # Event Hub name from infrastructure
    connection="EventHubConnectionString",
    consumer_group="functions-processor"
)
def ProcessDetectionFromIoTHub(events: func.EventHubEvent):
    """
    Process detection events from IoT Hub via Event Hub.
    Triggered whenever a new message arrives.
    """
    for event in events:
        try:
            # Parse event body
            body = event.get_body().decode('utf-8')
            detection_data = json.loads(body)
            
            logging.info(f"Processing detection from device: {detection_data.get('device_id')}")
            
            # Process the detection
            process_detection_event(detection_data)
            
        except Exception as e:
            logging.error(f"Error processing detection event: {e}", exc_info=True)
            # Don't raise - let function succeed so message is acknowledged
            # In production, send to dead letter queue


# Timer trigger for device telemetry sync (every 5 minutes)
@app.timer_trigger(
    arg_name="timer",
    schedule="0 */5 * * * *",  # Every 5 minutes
    run_on_startup=False
)
def SyncDeviceTelemetry(timer: func.TimerRequest):
    """
    Periodically sync device telemetry from IoT Hub to database.
    Updates device status and health metrics.
    """
    try:
        logging.info("Starting device telemetry sync...")
        sync_device_telemetry()
        logging.info("Device telemetry sync completed")
        
    except Exception as e:
        logging.error(f"Error syncing device telemetry: {e}", exc_info=True)


# HTTP trigger for manual operations (admin only)
@app.route(route="admin/reprocess/{detection_id}", methods=["POST"], auth_level=func.AuthLevel.FUNCTION)
def ReprocessDetection(req: func.HttpRequest) -> func.HttpResponse:
    """
    Manually reprocess a detection.
    Requires function key for authentication.
    """
    try:
        detection_id = req.route_params.get('detection_id')
        
        if not detection_id:
            return func.HttpResponse(
                "Missing detection_id",
                status_code=400
            )
        
        logging.info(f"Manual reprocess requested for detection: {detection_id}")
        
        # TODO: Implement reprocessing logic
        
        return func.HttpResponse(
            json.dumps({"status": "success", "detection_id": detection_id}),
            mimetype="application/json"
        )
        
    except Exception as e:
        logging.error(f"Error reprocessing detection: {e}", exc_info=True)
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )
